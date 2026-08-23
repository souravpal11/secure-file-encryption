import os
import hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag


SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32


def generate_key(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600_000,
        dklen=KEY_SIZE
    )


def encrypt_data(data: bytes, password: str) -> bytes:
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)

    key = generate_key(password, salt)

    aes = AESGCM(key)

    encrypted_data = aes.encrypt(
        nonce,
        data,
        None
    )

    return salt + nonce + encrypted_data


def decrypt_data(encrypted_data: bytes, password: str) -> bytes:
    salt = encrypted_data[:SALT_SIZE]
    nonce = encrypted_data[SALT_SIZE:SALT_SIZE + NONCE_SIZE]
    ciphertext = encrypted_data[SALT_SIZE + NONCE_SIZE:]

    key = generate_key(password, salt)
    aes = AESGCM(key)

    try:
        decrypted_data = aes.decrypt(
            nonce,
            ciphertext,
            None
        )

        return decrypted_data

    except InvalidTag:
        raise ValueError(
            "Incorrect password or corrupted encrypted file."
        )

if __name__ == "__main__":
    original = b"Hello! This is my secret file."

    password = "MyStrongPassword123"

    encrypted = encrypt_data(original, password)

    print("Original:")
    print(original)

    print("\nEncrypted:")
    print(encrypted)

    wrong_password = "WrongPassword"

    print("\nTrying to decrypt with wrong password...")

    decrypted = decrypt_data(encrypted, wrong_password)

    print("\nDecrypted:")
    print(decrypted)