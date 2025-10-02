import os
import pandas as pd
from PIL import Image
from tqdm import tqdm

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models

import pytorch_lightning as pl
from pytorch_lightning import Trainer
from pytorch_lightning.loggers import CSVLogger
from pytorch_lightning.tuner.tuning import Tuner
from pytorch_lightning import LightningDataModule
import json

torch.set_float32_matmul_precision('medium')

CACHE_PATH = "tune_cache.json"

# Load metadata
colors = pd.read_csv("colors.csv")
parts = pd.read_csv("parts.csv")
categories = pd.read_csv("part_categories.csv")

# Create lookup tables
color2idx = {int(row["id"]): i for i, row in colors.iterrows()}
part2idx = {row["part_num"]: i for i, row in parts.iterrows()}
cat2idx = {int(row["id"]): i for i, row in categories.iterrows()}

idx2color = {v: k for k, v in color2idx.items()}
idx2part = {v: k for k, v in part2idx.items()}
idx2cat = {v: k for k, v in cat2idx.items()}

# Dataset
class LegoDataset(Dataset):
    def __init__(self, image_dir, transform=None):
        self.image_dir = image_dir
        self.transform = transform
        self.data = []

        # Preprocessing: Convert DataFrame to dictionary for fast lookups
        part_to_cat = dict(zip(parts["part_num"], parts["part_cat_id"]))
        processed = 0
        for fname in tqdm(os.listdir(image_dir)):
            if fname.endswith(".jpg"):
                try:
                    part_id, color_id = fname.replace(".jpg", "").split("_")
                    if part_id not in part_to_cat:
                        continue
                    cat_id = int(part_to_cat[part_id])
                    self.data.append((fname, int(color_id), part_id, cat_id))
                    processed += 1
                except Exception as e:
                    tqdm.write(f"[ERROR] Skipping file {fname} due to parsing error.")
                    if isinstance(e, KeyboardInterrupt):  # safer check
                        raise
                    continue
        tqdm.write(f"[INFO] Processed {processed} images.")

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        fname, color_id, part_id, cat_id = self.data[idx]
        img = Image.open(os.path.join(self.image_dir, fname)).convert("RGB")
        if self.transform:
            img = self.transform(img)
        return img, torch.tensor([
            color2idx[color_id],
            part2idx[part_id],
            cat2idx[cat_id]
        ])

class LegoDataModule(LightningDataModule):
    def __init__(self, image_dir, batch_size=32):
        super().__init__()
        self.image_dir = image_dir
        self.batch_size = batch_size
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor()
        ])

    def setup(self, stage=None):
        self.dataset = LegoDataset(self.image_dir, transform=self.transform)

    def train_dataloader(self):
        return DataLoader(self.dataset, batch_size=self.batch_size, shuffle=True, num_workers=4)


# LightningModule
class LegoClassifier(pl.LightningModule):
    def __init__(self, num_colors, num_parts, num_categories, learning_rate=1e-4, batch_size=32):
        super().__init__()
        self.save_hyperparameters()
        self.backbone = models.resnet18(pretrained=True)
        self.backbone.fc = nn.Identity()

        self.color_head = nn.Linear(512, num_colors)
        self.part_head = nn.Linear(512, num_parts)
        self.cat_head = nn.Linear(512, num_categories)

        self.criterion = nn.CrossEntropyLoss()

    def forward(self, x):
        x = self.backbone(x)
        return self.color_head(x), self.part_head(x), self.cat_head(x)

    def training_step(self, batch, batch_idx):
        imgs, targets = batch
        out_color, out_part, out_cat = self(imgs)

        loss = (
            self.criterion(out_color, targets[:, 0]) +
            self.criterion(out_part, targets[:, 1]) +
            self.criterion(out_cat, targets[:, 2])
        )

        self.log("train_loss", loss)
        return loss

    def configure_optimizers(self):
        return optim.Adam(self.parameters(), lr=self.hparams.learning_rate)


if __name__ == "__main__":
    import json
    CACHE_PATH = "tune_cache.json"


    # Try to load cached values
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r") as f:
            cache = json.load(f)
        cached_batch_size = cache.get("batch_size", 32)
        cached_lr = cache.get("learning_rate", 1e-4)
        print(f"✅ Loaded cached values: batch_size={cached_batch_size}, lr={cached_lr}")
    else:
        cached_batch_size = 32
        cached_lr = 1e-4

    datamodule = LegoDataModule("images", batch_size=cached_batch_size)


    model = LegoClassifier(
        num_colors=len(color2idx),
        num_parts=len(part2idx),
        num_categories=len(cat2idx),
        learning_rate=cached_lr,
        batch_size=cached_batch_size,
    )

    logger = CSVLogger("logs", name="lego")
    trainer = Trainer(max_epochs=1000, accelerator="auto", logger=logger)
    tuner = Tuner(trainer)

    # Only tune if no cache exists
    if not os.path.exists(CACHE_PATH):
        # Step 1: Batch size
        # new_batch_size = tuner.scale_batch_size(model, datamodule=datamodule)
        new_batch_size = 200
        model.hparams.batch_size = new_batch_size

        # Step 2: Learning rate
        lr_finder = tuner.lr_find(model, datamodule=datamodule)
        new_lr = lr_finder.suggestion()
        model.hparams.learning_rate = new_lr

        # Save to cache
        with open(CACHE_PATH, "w") as f:
            json.dump({
                "batch_size": new_batch_size,
                "learning_rate": new_lr
            }, f, indent=2)

        print(f"✅ Tuned and cached: batch_size={new_batch_size}, lr={new_lr}")

    # Final training
    trainer.fit(model, datamodule=datamodule)
