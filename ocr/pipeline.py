from pathlib import Path

from .preprocess import load_image, preprocess_image
from .engine import extract_text
from .postprocess import clean_text
from .export import save_results


def run_ocr(image_path: str, output_dir: str = "data/output"):
    path = Path(image_path)

    try:
        # 1. Load image
        image = load_image(str(path))

        # 2. Preprocess
        processed = preprocess_image(image)

        # 3. OCR
        raw_text = extract_text(processed)

        # 4. Clean text
        cleaned_text = clean_text(raw_text)

        # 5. Prepare metadata
        metadata = {
            "source": str(path),
            "filename": path.name,
            "engine": "tesseract",
            "success": True
        }

        # 6. Save results
        save_results(
            output_dir=output_dir,
            filename=path.stem,
            text=cleaned_text,
            metadata=metadata
        )

        return metadata

    except Exception as e:
        return {
            "source": str(path),
            "engine": "tesseract",
            "success": False,
            "error": str(e)
        }

def run_ocr_batch(input_dir: str, output_dir: str = "data/output"):
    from pathlib import Path

    input_path = Path(input_dir)

    if not input_path.exists():
        raise FileNotFoundError(f"Input directory not found: {input_dir}")

    results = []

    # Supported formats (reuse same logic)
    supported_formats = {".png", ".jpg", ".jpeg"}

    for file in input_path.iterdir():
        if file.suffix.lower() in supported_formats:
            print(f"Processing: {file.name}")

            result = run_ocr(str(file), output_dir)
            results.append(result)

    return results