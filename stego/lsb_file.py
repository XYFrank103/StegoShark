import os
from PIL import Image
from typing import Tuple
from crypto.aes_crypto import encrypt_data, decrypt_data

MAGIC_HEADER = b'STEGO_FILE'
HEADER_LEN = len(MAGIC_HEADER)
EXT_LEN = 8
LENGTH_FIELD_SIZE = 4
KEY_BITS_FIELD_SIZE = 1

def _bytes_to_bits(data: bytes) -> str:
    return ''.join(f'{byte:08b}' for byte in data)

def _bits_to_bytes(bits: str) -> bytes:
    return bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))

def hide_file_in_image(file_path: str, image_path: str, output_path: str, password: str, key_bits: int = 128):
    with open(file_path, 'rb') as f:
        content = f.read()
    encrypted = encrypt_data(content, password, key_bits)

    ext = os.path.splitext(file_path)[1].lstrip('.').encode()[:EXT_LEN]
    ext = ext.ljust(EXT_LEN, b' ')

    length_bytes = len(encrypted).to_bytes(LENGTH_FIELD_SIZE, byteorder='big')
    key_bits_byte = (1 if key_bits == 256 else 0).to_bytes(KEY_BITS_FIELD_SIZE, byteorder='big')

    payload = MAGIC_HEADER + ext + length_bytes + key_bits_byte + encrypted
    bitstream = _bytes_to_bits(payload)

    image = Image.open(image_path).convert("RGB")
    pixels = image.load()
    width, height = image.size
    total_capacity = width * height * 3

    if len(bitstream) > total_capacity:
        raise ValueError("File too large to embed in this image!")

    index = 0
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            if index < len(bitstream): r = (r & 0xFE) | int(bitstream[index]); index += 1
            if index < len(bitstream): g = (g & 0xFE) | int(bitstream[index]); index += 1
            if index < len(bitstream): b = (b & 0xFE) | int(bitstream[index]); index += 1
            pixels[x, y] = (r, g, b)
            if index >= len(bitstream): break
        if index >= len(bitstream): break

    image.save(output_path)

def extract_file_from_image(image_path: str, password: str) -> Tuple[bytes, str]:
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
        raise ValueError("This image does not contain hidden file data.")

    ext_start = HEADER_LEN
    length_start = ext_start + EXT_LEN
    keybits_start = length_start + LENGTH_FIELD_SIZE
    data_start = keybits_start + KEY_BITS_FIELD_SIZE

    ext = raw[ext_start:length_start].rstrip(b' ').decode()
    data_len = int.from_bytes(raw[length_start:keybits_start], byteorder='big')
    key_bits = 256 if raw[keybits_start] == 1 else 128

    encrypted_data = raw[data_start:data_start + data_len]
    decrypted = decrypt_data(encrypted_data, password, key_bits)
    return decrypted, ext
