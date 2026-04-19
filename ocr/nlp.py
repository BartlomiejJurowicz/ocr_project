from textblob import TextBlob
import re


def analyze_text_content(text: str) -> dict:
    """Oblicza metryki tekstu i sentyment."""
    if not text or len(text.strip()) < 2:
        return {
            "word_count": 0,
            "char_count": 0,
            "sentiment": "N/A",
            "score": 0,
            "subjectivity": 0
        }

    # Liczenie słów i znaków
    words = re.findall(r'\w+', text)
    word_count = len(words)
    char_count = len(text)

    # Analiza NLP
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    if polarity > 0.1:
        sentiment = "Pozytywny"
    elif polarity < -0.1:
        sentiment = "Negatywny"
    else:
        sentiment = "Neutralny"

    return {
        "word_count": word_count,
        "char_count": char_count,
        "sentiment": sentiment,
        "score": round(polarity, 2),
        "subjectivity": round(blob.sentiment.subjectivity, 2)
    }