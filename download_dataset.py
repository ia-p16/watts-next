import urllib.request
import polars as pl
import os
        
PAGE_URL = "https://portail.agenceore.fr/pages/explore?explorepath=datasets%2Fconsommation-annuelle-d-electricite-et-gaz-par-commune"
METADATA_URL = "https://opendata.agenceore.fr/data-fair/api/v1/datasets/consommation-annuelle-d-electricite-et-gaz-par-commune"
METADATA_FILE = os.path.join("data", "consommation-annuelle-d-electricite-et-gaz-par-commune-metadata.json")

CSV_URL = "https://opendata.agenceore.fr/data-fair/api/v1/datasets/noxwlxv702-ohfyt76f-a3y9/data-files/ORE-consommation-electrique-par-secteur-dactivite-commune_20251203_171113.csv"
CSV_FILE = os.path.join("data", "consommation-annuelle-d-electricite-et-gaz-par-commune.csv")
PARQUET_FILE = os.path.join("data", "consommation-annuelle-d-electricite-et-gaz-par-commune.parquet")

if not os.path.exists(PARQUET_FILE):
    print("Downloading CSV (~800MB)...")
    urllib.request.urlretrieve(CSV_URL, CSV_FILE)
    
    print("Converting to Parquet...")
    pl.read_csv(CSV_FILE, separator=";", try_parse_dates=True).write_parquet(
        PARQUET_FILE, compression="zstd"
    )
    
    #os.remove(CSV_FILE)  # Clean up CSV
    print("Done! ✅")
else:
    print("Parquet file already exists ✅")

# Download metadata (optional)
if not os.path.exists(METADATA_FILE):
    print("Downloading metadata...")
    urllib.request.urlretrieve(METADATA_URL, METADATA_FILE)
    print("Done! ✅")
else:
    print("Metadata file already exists ✅")