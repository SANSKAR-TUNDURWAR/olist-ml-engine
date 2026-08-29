# src/data/download_kaggle.py
import os
import zipfile
from pathlib import Path
from kaggle.api.kaggle_api_extended import KaggleApi

DATASET_NAME = "olistbr/brazilian-ecommerce"
TARGET_DIR = Path("data/raw")

def download_and_extract_olist_data():
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    
    print(f"Authenticating with Kaggle API...")
    api = KaggleApi()
    api.authenticate()
    
    print(f"Downloading dataset '{DATASET_NAME}' to {TARGET_DIR}...")
    api.dataset_download_files(DATASET_NAME, path=str(TARGET_DIR), unzip=False)
    
    zip_path = TARGET_DIR / f"{DATASET_NAME.split('/')[-1]}.zip"
    if zip_path.exists():
        print(f"Unzipping {zip_path.name}...")
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(TARGET_DIR)
        
        # Clean up zip archive
        os.remove(zip_path)
        print("Dataset extracted successfully.")
    else:
        print("Download completed directly (unzipped).")

if __name__ == "__main__":
    download_and_extract_olist_data()