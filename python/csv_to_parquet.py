from pathlib import Path
import pandas as pd

# Project-relative paths (works from /opt/Gold)
RAW_DIR = Path("datasets/raw")
PARQUET_DIR = Path("datasets/parquet")


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names to lowercase snake_case for SQL/Iceberg compatibility."""
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )
    return df


def convert_csv_to_parquet(csv_path: Path, output_dir: Path) -> None:
    """Convert a single CSV file to Snappy-compressed Parquet format."""
    output_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = output_dir / f"{csv_path.stem}.parquet"

    print(f"Reading {csv_path}...")
    df = pd.read_csv(csv_path, low_memory=False)
    df = clean_column_names(df)

    df.to_parquet(parquet_path, engine="pyarrow", compression="snappy", index=False)

    csv_mb = csv_path.stat().st_size / (1024 * 1024)
    parquet_mb = parquet_path.stat().st_size / (1024 * 1024)
    savings = (1 - parquet_mb / csv_mb) * 100 if csv_mb > 0 else 0

    print(f"Saved: {parquet_path}")
    print(f"Rows: {len(df):,} | Columns: {len(df.columns)}")
    print(f"Size: CSV {csv_mb:.2f} MB -> Parquet {parquet_mb:.2f} MB (saved {savings:.1f}%)")
    print("-" * 60)


def main() -> None:
    csv_files = sorted(RAW_DIR.glob("*.csv"))
    if not csv_files:
        print(f"No CSV files found in {RAW_DIR.resolve()}")
        return

    for csv_file in csv_files:
        convert_csv_to_parquet(csv_file, PARQUET_DIR)

    print("Conversion complete.")


if __name__ == "__main__":
    main()
