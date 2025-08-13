from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Util.Padding import pad, unpad

PBKDF2_ITERATIONS = 100_000
SALT_SIZE = 16
IV_SIZE = 16

def derive_key(password: str, salt: bytes, key_size: int = 16) -> bytes:
    return PBKDF2(password, salt, dkLen=key_size, count=PBKDF2_ITERATIONS)

def encrypt_data(data: bytes, password: str, key_bits: int = 128) -> bytes:
    salt = get_random_bytes(SALT_SIZE)
    iv = get_random_bytes(IV_SIZE)
    key_size = 16 if key_bits == 128 else 32
    key = derive_key(password, salt, key_size)

    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(data, AES.block_size))

    return salt + iv + ciphertext

def decrypt_data(encrypted_data: bytes, password: str, key_bits: int = 128) -> bytes:
    try:
        salt = encrypted_data[:SALT_SIZE]
        iv = encrypted_data[SALT_SIZE:SALT_SIZE + IV_SIZE]
        ciphertext = encrypted_data[SALT_SIZE + IV_SIZE:]

        key_size = 16 if key_bits == 128 else 32
        key = derive_key(password, salt, key_size)

        cipher = AES.new(key, AES.MODE_CBC, iv)
        return unpad(cipher.decrypt(ciphertext), AES.block_size)
    except (ValueError, KeyError):
        raise ValueError("Incorrect password or corrupted data.")
