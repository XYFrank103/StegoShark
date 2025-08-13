import wave
import os
from crypto.aes_crypto import encrypt_data, decrypt_data

MAGIC_HEADER = b'STEGFILE'

def bytes_to_bits(data: bytes) -> list[int]:
    return [int(bit) for byte in data for bit in f'{byte:08b}']

def bits_to_bytes(bits: list[int]) -> bytes:
    byte_list = []
    for b in range(0, len(bits), 8):
        byte = bits[b:b+8]
        if len(byte) < 8:
            break
        byte_list.append(int(''.join(str(bit) for bit in byte), 2))
    return bytes(byte_list)

def hide_file_in_wav_encrypted(input_wav_path: str, output_wav_path: str, file_to_hide: str, password: str, key_bits: int = 128):
    with open(file_to_hide, 'rb') as f:
        file_data = f.read()
    file_ext = os.path.splitext(file_to_hide)[1][1:]

    encrypted_data = encrypt_data(file_data, password, key_bits)

    ext_bytes = file_ext.encode()
    if len(ext_bytes) > 255:
        raise ValueError("File extension too long.")
    
    algo_byte = b'\x10' if key_bits == 128 else b'\x20'

    payload = (
        MAGIC_HEADER +
        algo_byte +
        len(ext_bytes).to_bytes(1, 'big') +
        ext_bytes +
        len(encrypted_data).to_bytes(4, 'big') +
        encrypted_data
    )
    payload_bits = bytes_to_bits(payload)

    with wave.open(input_wav_path, 'rb') as wav:
        params = wav.getparams()
        frames = bytearray(wav.readframes(wav.getnframes()))

    if len(payload_bits) > len(frames):
        raise ValueError("File too large to hide in the selected WAV file.")

    for i, bit in enumerate(payload_bits):
        frames[i] = (frames[i] & 0b11111110) | bit

    with wave.open(output_wav_path, 'wb') as out_wav:
        out_wav.setparams(params)
        out_wav.writeframes(bytes(frames))

def extract_file_from_wav_encrypted(stego_wav_path: str, password: str) -> tuple[bytes, str, int]:
    with wave.open(stego_wav_path, 'rb') as wav:
        frames = bytearray(wav.readframes(wav.getnframes()))

    header_bits = [frames[i] & 1 for i in range(80)]
    header_bytes = bits_to_bytes(header_bits)

    if not header_bytes.startswith(MAGIC_HEADER):
        raise ValueError("No hidden file found in audio.")

    algo_flag = header_bytes[8]
    key_bits = 128 if algo_flag == 0x10 else 256 if algo_flag == 0x20 else None
    if key_bits is None:
        raise ValueError("Unknown encryption method in stego file.")

    ext_len = header_bytes[9]
    ext_bits = [frames[i] & 1 for i in range(80, 80 + ext_len * 8)]
    ext = bits_to_bytes(ext_bits).decode()

    length_bits_start = 80 + ext_len * 8
    length_bits = [frames[i] & 1 for i in range(length_bits_start, length_bits_start + 32)]
    data_len = int.from_bytes(bits_to_bytes(length_bits), 'big')

    total_header_bits = (10 + ext_len + 4) * 8
    total_bits = total_header_bits + data_len * 8

    if total_bits > len(frames):
        raise ValueError("Corrupted or incomplete stego audio file.")

    data_bits = [frames[i] & 1 for i in range(total_header_bits, total_bits)]
    encrypted_data = bits_to_bytes(data_bits)

    decrypted_data = decrypt_data(encrypted_data, password, key_bits)
    return decrypted_data, ext, key_bits
