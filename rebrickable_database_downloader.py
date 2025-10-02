import os
import requests
import zipfile

target_dir = "./backend/data/"

# URLs to download
urls = [
    "http://cdn.rebrickable.com/media/downloads/colors.csv.zip",
    "http://cdn.rebrickable.com/media/downloads/parts.csv.zip",
    "http://cdn.rebrickable.com/media/downloads/elements.csv.zip",
    "http://cdn.rebrickable.com/media/downloads/part_categories.csv.zip",
]

# Ensure target_dir exists
os.makedirs(target_dir, exist_ok=True)

def download_and_unzip(url, dest_dir):
    filename = url.split("/")[-1]  # e.g., colors.csv.zip
    zip_path = os.path.join(dest_dir, filename)

    print(f"Downloading {url}...")
    response = requests.get(url)
    response.raise_for_status()

    with open(zip_path, "wb") as f:
        f.write(response.content)

    print(f"Unzipping {zip_path}...")
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(dest_dir)

    os.remove(zip_path)
    print(f"Finished {filename}")

for url in urls:
    download_and_unzip(url, target_dir)

print("All files downloaded and unpacked into " + target_dir)
