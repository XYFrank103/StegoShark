from pathlib import Path

def is_supported_image(filename: str) -> bool:
    allowed_extensions = {'.png', '.bmp', '.tiff', '.jpg', '.jpeg', '.gif'}
    return Path(filename).suffix.lower() in allowed_extensions

def is_lossy_format(filename: str) -> bool:
    lossy_ext = {'.jpg', '.jpeg', '.gif'}
    return Path(filename).suffix.lower() in lossy_ext
