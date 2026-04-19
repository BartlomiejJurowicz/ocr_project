# Używamy lekkiego obrazu Pythona
FROM python:3.10-slim

# Instalujemy zależności systemowe (Tesseract i biblioteki dla OpenCV)
# Instalujemy zależności systemowe (Tesseract i biblioteki dla OpenCV)
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    libgl1 \
    libglib2.0-0 \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Ustawiamy katalog roboczy
WORKDIR /app

# Kopiujemy plik z bibliotekami i instalujemy je
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kopiujemy resztę projektu
COPY . .

# Tworzymy strukturę folderów na dane
RUN mkdir -p data/output

# Streamlit działa na porcie 8501
EXPOSE 8501

# Komenda startowa
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]