from PIL import Image
from crypto.aes_crypto import encrypt_data, decrypt_data

MAGIC_HEADER = b'STEGO_TEXT'
HEADER_LEN = len(MAGIC_HEADER)
LENGTH_FIELD_SIZE = 4

def _bytes_to_bits(data: bytes) -> str:
    return ''.join(f'{byte:08b}' for byte in data)

def _bits_to_bytes(bits: str) -> bytes:
    return bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))

def hide_text_in_image(image_path: str, output_path: str, text: str, password: str, key_bits: int = 128):
    encrypted = encrypt_data(text.encode(), password, key_bits)
    length_bytes = len(encrypted).to_bytes(LENGTH_FIELD_SIZE, byteorder='big')
    payload = MAGIC_HEADER + length_bytes + encrypted
    bitstream = _bytes_to_bits(payload)

    image = Image.open(image_path).convert("RGB")
    pixels = image.load()
    width, height = image.size
    total_capacity = width * height * 3

    if len(bitstream) > total_capacity:
        raise ValueError("Text too large to embed in this image!")

    index = 0
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            if index < len(bitstream):
                r = (r & 0xFE) | int(bitstream[index])
                index += 1
            if index < len(bitstream):
                g = (g & 0xFE) | int(bitstream[index])
                index += 1
            if index < len(bitstream):
                b = (b & 0xFE) | int(bitstream[index])
                index += 1
            pixels[x, y] = (r, g, b)
            if index >= len(bitstream):
                break
        if index >= len(bitstream):
            break

    image.save(output_path)

def extract_text_from_image(image_path: str, password: str, key_bits: int = 128) -> str:
    image = Image.open(image_path).convert("RGB")
    pixels = image.load()
    width, height = image.size

    bitstream = ""
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            bitstream += f'{r & 1}{g & 1}{b & 1}'

    raw = _bits_to_bytes(bitstream)
    
    if not raw.startswith(MAGIC_HEADER):
        raise ValueError("This image does not contain hidden text.")

    length_bytes = raw[HEADER_LEN:HEADER_LEN + LENGTH_FIELD_SIZE]
    data_len = int.from_bytes(length_bytes, byteorder='big')
    encrypted_data = raw[HEADER_LEN + LENGTH_FIELD_SIZE:HEADER_LEN + LENGTH_FIELD_SIZE + data_len]

    decrypted = decrypt_data(encrypted_data, password, key_bits)
    return decrypted.decode()
