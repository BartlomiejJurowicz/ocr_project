import json
from pathlib import Path


def save_results(output_dir: str, filename: str, text: str, metadata: dict):
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Save TXT
    txt_path = output_path / f"{filename}.txt"
    txt_path.write_text(text, encoding="utf-8")

    # Save JSON
    json_path = output_path / f"{filename}.json"
    json_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )