def clean_text(text: str) -> str:
    # 1. Strip leading/trailing whitespace
    text = text.strip()

    # 2. Replace line breaks with spaces
    text = text.replace("\n", " ")

    # 3. Normalize multiple spaces → single space
    import re
    text = re.sub(r"\s+", " ", text)

    return text