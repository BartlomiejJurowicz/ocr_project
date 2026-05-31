# OCR AI Pipeline

A Streamlit application for extracting text from images using OCR, analyzing the extracted text, and generating an additional explanation/comment with a local Ollama model.

The project supports:

- uploading one or multiple images,
- OCR text extraction with Tesseract,
- simple text metrics and sentiment analysis,
- manual user verification of OCR and NLP quality,
- optional local LLM explanation using Ollama and `gemma4:26b`,
- running the app locally or with Docker.

---

## Project structure

```text
ocr_project/
├── app.py                  # Streamlit application
├── main.py                 # CLI entrypoint
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker image definition
├── docker-compose.yml      # Docker Compose setup
├── README.md               # Project documentation
└── ocr/
    ├── engine.py           # Tesseract OCR logic
    ├── export.py           # Saving TXT and JSON results
    ├── llm.py              # Ollama/Gemma API connection
    ├── nlp.py              # Text metrics and sentiment analysis
    ├── pipeline.py         # OCR pipeline orchestration
    ├── postprocess.py      # Text cleanup
    └── preprocess.py       # Image preprocessing
```

---

## Requirements

### Basic requirements

- Python 3.10+
- Tesseract OCR
- Ollama, if you want to use the Gemma explanation feature
- Docker, if you want to run the app in a container

### Python dependencies

The `requirements.txt` file should include:

```text
streamlit
pytesseract
opencv-python-headless
textblob
numpy
requests
```

`requests` is required for sending OCR text from the Streamlit app to the local Ollama API.

---

## Ollama / Gemma configuration

This project can send the OCR text extracted from an image to a local Ollama model. The model then returns a short explanation or comment about the extracted text.

The expected model for this project is:

```text
gemma4:26b
```

### 1. Install Ollama

Install Ollama from the official website:

```text
https://ollama.com
```

After installation, check that Ollama is available:

```bash
ollama --version
```

### 2. Pull the required model

```bash
ollama pull gemma4:26b
```

Check that the model is installed:

```bash
ollama list
```

You should see `gemma4:26b` in the list.

### 3. Test Ollama locally

Before running the Streamlit app, test the Ollama API directly:

```bash
curl http://localhost:11434/api/generate \
  -d '{"model":"gemma4:26b","prompt":"Say hello in Polish","stream":false}'
```

If this returns a response, Ollama is working correctly.

---

## Running the app without Docker

Use this option if you want to run Streamlit directly on your machine.

### 1. Clone the repository

```bash
git clone https://github.com/BartlomiejJurowicz/ocr_project.git
cd ocr_project
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Ollama environment variables

For local non-Docker usage, the Ollama URL should point to `localhost`:

```bash
export OLLAMA_MODEL=gemma4:26b
export OLLAMA_URL=http://localhost:11434/api/generate
```

On Windows PowerShell:

```powershell
$env:OLLAMA_MODEL="gemma4:26b"
$env:OLLAMA_URL="http://localhost:11434/api/generate"
```

### 4. Start Streamlit

```bash
streamlit run app.py
```

Then open the Streamlit URL shown in the terminal, usually:

```text
http://localhost:8501
```

---

## Running the app with Docker

Use this option if you want to run the Streamlit app in Docker while Ollama runs on your host machine.

Important: when Streamlit runs inside Docker, `localhost` means the Docker container itself, not your computer. Because Ollama runs on the host machine, the Docker container should use:

```text
http://host.docker.internal:11434/api/generate
```

### Example `docker-compose.yml`

```yaml
version: "3.8"

services:
  ocr-app:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./data/output:/app/data/output
    environment:
      - OLLAMA_MODEL=gemma4:26b
      - OLLAMA_URL=http://host.docker.internal:11434/api/generate
    extra_hosts:
      - "host.docker.internal:host-gateway"
```

The `extra_hosts` section is especially useful on Linux, where `host.docker.internal` may not work automatically.

### Start the Docker app

```bash
docker-compose up --build
```

Then open:

```text
http://localhost:8501
```

---

## How the application works

The processing flow is:

```text
Image upload
→ image preprocessing
→ OCR with Tesseract
→ text cleanup
→ NLP metrics
→ Gemma/Ollama explanation
→ result preview in Streamlit
→ optional user feedback saved to JSON
```

The Gemma step does not receive the image directly. It receives only the text extracted by OCR.

---

## CLI usage

The project also includes a command-line entrypoint.

Process a single image:

```bash
python main.py --input path/to/image.png --output data/output
```

Process all supported images from a directory:

```bash
python main.py --input path/to/images --output data/output
```

Supported image formats:

```text
.png
.jpg
.jpeg
```

---

## Output files

For each processed image, the app saves files inside `data/output`:

```text
image_name.txt      # cleaned OCR text
image_name.json     # metadata, NLP metrics, Gemma comment, user feedback
```

The JSON file can include:

- source image name,
- OCR engine information,
- OCR success status,
- NLP metrics,
- Gemma explanation/comment,
- manual user feedback.

---

## Troubleshooting

### Ollama model name is wrong

Check the exact model name:

```bash
ollama list
```

If the model name is different from `gemma4:26b`, update `OLLAMA_MODEL`.

---

### Ollama is not running

Test the API:

```bash
curl http://localhost:11434/api/generate \
  -d '{"model":"gemma4:26b","prompt":"test","stream":false}'
```

If this fails, start Ollama and try again.

---

### Docker cannot resolve `host.docker.internal`

If the app shows an error like:

```text
Failed to resolve 'host.docker.internal'
```

add this to the Streamlit service in `docker-compose.yml`:

```yaml
extra_hosts:
  - "host.docker.internal:host-gateway"
```

Then rebuild:

```bash
docker-compose down
docker-compose up --build
```

---

### Docker cannot connect to Ollama

Make sure your Docker environment uses:

```text
OLLAMA_URL=http://host.docker.internal:11434/api/generate
```

not:

```text
OLLAMA_URL=http://localhost:11434/api/generate
```

Inside Docker, `localhost` points to the container, not the host machine.

---

### Gemma response is slow

`gemma4:26b` is a large model. The first response can take some time, especially without GPU acceleration.

You can check whether Ollama is processing the request:

```bash
ollama ps
```

---

## Notes

- The OCR engine uses Tesseract.
- The NLP metrics use TextBlob.
- The LLM explanation is optional, but Ollama must be installed and running if this feature is enabled.
- The app sends extracted OCR text to Ollama locally. No external cloud API is required.
