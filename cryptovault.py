import os
import hashlib
import argparse
from cryptography.hazmat.primitives import hashes, padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric import padding as rsa_padding

from cryptography.hazmat.primitives import serialization


def generate_hash(data):
    return hashlib.sha256(data).digest()

def generate_keys():

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    with open("private.pem", "wb") as file:
        file.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
        )

    with open("public.pem", "wb") as file:
        file.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

    print("RSA key pair generated!")

def load_public_key():

    with open("public.pem", "rb") as file:
        return serialization.load_pem_public_key(
            file.read()
        )

def load_private_key():

    with open("private.pem", "rb") as file:
        return serialization.load_pem_private_key(
            file.read(),
            password=None
        )

def encrypt_aes_key(aes_key):

    public_key = load_public_key()

    return public_key.encrypt(
        aes_key,
        rsa_padding.OAEP(
            mgf=rsa_padding.MGF1(
                algorithm=hashes.SHA256()
            ),
            algorithm=hashes.SHA256(),
            label=None
        )
    )



def decrypt_aes_key(encrypted_key):

    private_key = load_private_key()

    return private_key.decrypt(
        encrypted_key,
        rsa_padding.OAEP(
            mgf=rsa_padding.MGF1(
                algorithm=hashes.SHA256()
            ),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

def aes_encrypt(data, key, iv):

    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(data) + padder.finalize()

    cipher = Cipher(
        algorithms.AES(key),
        modes.CBC(iv)
    )
 
    encryptor = cipher.encryptor()

    ciphertext = (
        encryptor.update(padded_data)
        + encryptor.finalize()
    )

    return ciphertext


def aes_decrypt(ciphertext, key, iv):

    cipher = Cipher(
        algorithms.AES(key),
        modes.CBC(iv)
    )

    decryptor = cipher.decryptor()

    padded_data = (
        decryptor.update(ciphertext)
        + decryptor.finalize()
    )

    unpadder = padding.PKCS7(128).unpadder()

    data = (
        unpadder.update(padded_data)
        + unpadder.finalize()
    )

    return data



def encrypt_file(filename):

    with open(filename, "rb") as file:
        data = file.read()

    file_hash = generate_hash(data)

    aes_key = os.urandom(32)

    iv = os.urandom(16)

    ciphertext = aes_encrypt(
        data,
        aes_key,
        iv
    )

    encrypted_aes_key = encrypt_aes_key(
        aes_key
    )

    output_file = filename + ".enc"

    with open(output_file, "wb") as file:

        file.write(encrypted_aes_key)
        file.write(iv)
        file.write(file_hash)
        file.write(ciphertext)

    print("Encrypted successfully!")

def decrypt_file(filename):

    with open(filename, "rb") as file:

        encrypted_aes_key = file.read(256)

        iv = file.read(16)

        stored_hash = file.read(32)

        ciphertext = file.read()

    try:

        aes_key = decrypt_aes_key(
            encrypted_aes_key
        )

        plaintext = aes_decrypt(
            ciphertext,
            aes_key,
            iv
        )

    except Exception:

        print(
            "Wrong private key or corrupted file!"
        )

        return

    new_hash = generate_hash(
        plaintext
    )

    if new_hash == stored_hash:
        print("Integrity Verified")
    else:
        print("WARNING: File Tampered!")

    output_file = (
        "decrypted_"
        + filename.replace(".enc", "")
    )

    with open(output_file, "wb") as file:
        file.write(plaintext)

    print("Decrypted successfully!")

parser = argparse.ArgumentParser()

parser.add_argument(
    "operation",
    choices=["encrypt", "decrypt", "keygen"]
)

parser.add_argument(
    "filename",
    nargs="?"
)



args = parser.parse_args()

if args.operation == "keygen":
    generate_keys()

elif args.operation == "encrypt":

    if not args.filename:
        print("Encrypt requires filename ")
        exit()

    encrypt_file(
        args.filename
    )

elif args.operation == "decrypt":

    if not args.filename:
        print("Decrypt requires filename")
        exit()

    decrypt_file(
        args.filename
    )

