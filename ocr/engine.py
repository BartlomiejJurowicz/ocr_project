import pytesseract


# W ocr/engine.py
def extract_text(image):
    # Ustawiamy na 'eng', co przyspieszy i ułatwi pracę silnika
    custom_config = r'--oem 3 --psm 3'
    text = pytesseract.image_to_string(image, lang='eng', config=custom_config)

    # Mały hack na te kreski | zamiast I lub l:
    text = text.replace('|', 'I')
    return text.strip()