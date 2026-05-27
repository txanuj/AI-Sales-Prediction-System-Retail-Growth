import os
import urllib.request

def download_dataset():
    url = "https://raw.githubusercontent.com/bernardkilonzo-rigor/dataviz/main/data/Sample%20-%20Superstore.csv"
    output_dir = os.path.join("data", "raw")
    output_path = os.path.join(output_dir, "superstore.csv")

    # Create directories if they do not exist
    os.makedirs(output_dir, exist_ok=True)

    print(f"Downloading dataset from {url}...")
    try:
        urllib.request.urlretrieve(url, output_path)
        print(f"Dataset successfully downloaded and saved to {output_path}")
        
        # Verify file size and row count if pandas is available
        import pandas as pd
        df = pd.read_csv(output_path, encoding='windows-1252')
        print(f"Successfully loaded file. Shape: {df.shape}")
    except Exception as e:
        print(f"Error downloading dataset: {e}")

if __name__ == "__main__":
    download_dataset()
