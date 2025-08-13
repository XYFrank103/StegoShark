from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
import base64

def generate_rsa_keys(bits=2048):
    key = RSA.generate(bits)
    private_key_pem = key.export_key().decode()
    public_key_pem = key.publickey().export_key().decode()
    return public_key_pem, private_key_pem

def sign_file(file_path: str, private_key_pem: str) -> str:
    private_key = RSA.import_key(private_key_pem)

    with open(file_path, "rb") as f:
        data = f.read()
    h = SHA256.new(data)

    signature = pkcs1_15.new(private_key).sign(h)

    return base64.b64encode(signature).decode()

def verify_signature(file_path: str, signature_b64: str, public_key_pem: str) -> bool:
    public_key = RSA.import_key(public_key_pem)

    with open(file_path, "rb") as f:
        data = f.read()
    h = SHA256.new(data)

    try:
        signature = base64.b64decode(signature_b64)
        pkcs1_15.new(public_key).verify(h, signature)
        return True
    except (ValueError, TypeError):
        return False
