import argparse
from pathlib import Path

from ocr.pipeline import run_ocr, run_ocr_batch


def main():
    parser = argparse.ArgumentParser(description="OCR Pipeline")

    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="Path to input image or directory"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="data/output",
        help="Output directory"
    )

    args = parser.parse_args()

    input_path = Path(args.input)

    if input_path.is_file():
        print(f"Processing single file: {input_path.name}")
        result = run_ocr(str(input_path), args.output)
        print(result)

    elif input_path.is_dir():
        print(f"Processing directory: {input_path}")
        results = run_ocr_batch(str(input_path), args.output)
        print(f"Processed {len(results)} files")

    else:
        raise ValueError("Invalid input path")


if __name__ == "__main__":
    main()