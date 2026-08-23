import os
import hashlib
import json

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


def encrypt_file_data(
    file_data: bytes,
    filename: str,
    password: str
) -> bytes:

    file_info = {
        "filename": filename,
        "data": file_data.hex()
    }

    data_to_encrypt = json.dumps(
        file_info
    ).encode("utf-8")

    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)

    key = generate_key(password, salt)

    aes = AESGCM(key)

    encrypted_data = aes.encrypt(
        nonce,
        data_to_encrypt,
        None
    )

    return salt + nonce + encrypted_data


def decrypt_file_data(
    encrypted_data: bytes,
    password: str
):
    try:
        salt = encrypted_data[:SALT_SIZE]

        nonce = encrypted_data[
            SALT_SIZE:SALT_SIZE + NONCE_SIZE
        ]

        ciphertext = encrypted_data[
            SALT_SIZE + NONCE_SIZE:
        ]

        key = generate_key(password, salt)

        aes = AESGCM(key)

        decrypted_data = aes.decrypt(
            nonce,
            ciphertext,
            None
        )

        file_info = json.loads(
            decrypted_data.decode("utf-8")
        )

        original_data = bytes.fromhex(
            file_info["data"]
        )

        return original_data, file_info["filename"]

    except InvalidTag:
        raise ValueError(
            "Incorrect password or corrupted encrypted file."
        )