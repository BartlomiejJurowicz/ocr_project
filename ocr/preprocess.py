from pathlib import Path
import cv2

SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg"}


def load_image(image_path: str):
    path = Path(image_path)

    # 1. Check if file exists
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    # 2. Check file extension
    if path.suffix.lower() not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported format: {path.suffix}")

    # 3. Load image
    image = cv2.imread(str(path))

    # 4. Check if loading succeeded
    if image is None:
        raise ValueError(f"Failed to load image: {image_path}")

    return image

def preprocess_image(image):
    import cv2

    # 1. Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 2. Apply thresholding (binary image)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)

    return thresh