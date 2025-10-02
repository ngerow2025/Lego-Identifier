import pandas as pd
import requests
import os
import time
from tqdm import tqdm

# Load CSV
csv_file = 'elements.csv'  # Replace with your actual file path
df = pd.read_csv(csv_file)

# Create output directory
output_dir = './backend/static/pretrain/'
os.makedirs(output_dir, exist_ok=True)

# Rate limit in seconds
RATE_LIMIT = 0.001  # seconds

# Loop with progress bar
for _, row in tqdm(df.iterrows(), total=len(df), desc="Downloading images"):
    element_id = str(row['element_id']).strip()
    part_id = str(row['part_num']).strip()
    color_id = str(row['color_id']).strip()

    url = f'https://images.brickset.com/parts/{element_id}.jpg'
    filename = f'{part_id}_{color_id}.jpg'
    output_path = os.path.join(output_dir, filename)

    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            with open(output_path, 'wb') as f:
                f.write(response.content)
        elif response.status_code == 404:
            tqdm.write(f"[404] Not found: {element_id}")
        else:
            tqdm.write(f"[{response.status_code}] Error for {element_id}")
    except requests.RequestException as e:
        tqdm.write(f"[ERROR] {element_id}: {e}")

    time.sleep(RATE_LIMIT)
