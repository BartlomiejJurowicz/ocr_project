import requests


def explain_text_with_gemma(
    text: str,
    model: str = "gemma4:26b",
    ollama_url: str = "http://localhost:11434/api/generate"
) -> dict:
    if not text or len(text.strip()) < 5:
        return {
            "success": False,
            "comment": "Brak wystarczającej ilości tekstu do analizy."
        }

    prompt = f"""
You are helping analyze OCR text extracted from an image.

Text:
{text}

Give a short, useful explanation of what this text is about.
Also mention if the OCR text looks unclear, broken, or incomplete.

Answer in simple Polish.
"""

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(ollama_url, json=payload, timeout=120)
        response.raise_for_status()

        data = response.json()

        return {
            "success": True,
            "model": model,
            "comment": data.get("response", "").strip()
        }

    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "model": model,
            "error": str(e),
            "comment": "Nie udało się połączyć z Ollama/Gemma."
        }