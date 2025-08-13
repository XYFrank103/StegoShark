import wave
from crypto.aes_crypto import encrypt_data as aes_encrypt, decrypt_data as aes_decrypt

END_MARKER = '1111111111111110'

def _text_to_bits(text: str) -> str:
    return ''.join(f'{ord(c):08b}' for c in text) + END_MARKER

def _bits_to_text(bits: str) -> str:
    chars = [bits[i:i+8] for i in range(0, len(bits), 8)]
    return ''.join(chr(int(b, 2)) for b in chars)

def hide_text_in_wav(cover_wav_path: str, output_wav_path: str, secret_text: str) -> None:
    with wave.open(cover_wav_path, 'rb') as wav_in:
        params = wav_in.getparams()
        frames = bytearray(wav_in.readframes(wav_in.getnframes()))

    bits = _text_to_bits(secret_text)
    if len(bits) > len(frames):
        raise ValueError("Text too long to hide in this audio file.")

    for i in range(len(bits)):
        frames[i] = (frames[i] & 0xFE) | int(bits[i])

    with wave.open(output_wav_path, 'wb') as wav_out:
        wav_out.setparams(params)
        wav_out.writeframes(frames)

def extract_text_from_wav(stego_wav_path: str) -> str:
    with wave.open(stego_wav_path, 'rb') as wav_in:
        frames = bytearray(wav_in.readframes(wav_in.getnframes()))

    bits = ''.join(str(frame & 1) for frame in frames)
    end_index = bits.find(END_MARKER)
    if end_index == -1:
        raise ValueError("No hidden message found.")

    message_bits = bits[:end_index]
    return _bits_to_text(message_bits)

def hide_text_in_wav_encrypted(cover_wav_path: str, output_wav_path: str, secret_text: str, password: str) -> None:
    encrypted_data = aes_encrypt(secret_text.encode('utf-8'), password, key_bits=128)
    bits = ''.join(f'{byte:08b}' for byte in encrypted_data) + END_MARKER

    with wave.open(cover_wav_path, 'rb') as wav_in:
        params = wav_in.getparams()
        frames = bytearray(wav_in.readframes(wav_in.getnframes()))

    if len(bits) > len(frames):
        raise ValueError("Encrypted data too large to hide in this audio file.")

    for i in range(len(bits)):
        frames[i] = (frames[i] & 0xFE) | int(bits[i])

    with wave.open(output_wav_path, 'wb') as wav_out:
        wav_out.setparams(params)
        wav_out.writeframes(frames)

def extract_text_from_wav_encrypted(stego_wav_path: str, password: str) -> str:
    with wave.open(stego_wav_path, 'rb') as wav_in:
        frames = bytearray(wav_in.readframes(wav_in.getnframes()))

    bits = ''.join(str(frame & 1) for frame in frames)
    end_index = bits.find(END_MARKER)
    if end_index == -1:
        raise ValueError("No hidden encrypted message found.")

    encrypted_bits = bits[:end_index]
    encrypted_bytes = bytes(int(encrypted_bits[i:i+8], 2) for i in range(0, len(encrypted_bits), 8))

    decrypted_data = aes_decrypt(encrypted_bytes, password, key_bits=128)
    return decrypted_data.decode('utf-8')
