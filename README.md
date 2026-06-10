# CryptoVault

CryptoVault is a Python command-line file encryption tool that demonstrates the evolution of cryptographic systems from classical ciphers to modern hybrid encryption.

## Features

* Caesar Cipher Encryption (Stage 1)
* SHA-256 Integrity Verification (Stage 2)
* AES-256-CBC Encryption (Stage 3)
* RSA-2048 Key Generation and Hybrid Encryption (Stage 4)
* Support for text and binary files
* Command-line interface

## Requirements

```bash
pip install cryptography
```

## Usage

Generate RSA Keys:

```bash
python cryptovault.py keygen
```

Encrypt a File:

```bash
python cryptovault.py encrypt <filename>
```

Decrypt a File:

```bash
python cryptovault.py decrypt <filename>.enc
```

## Project Structure

```text
cryptovault.py
public.pem
private.pem
README.md
```

## Concepts Covered

* Classical Cryptography
* Hashing and Integrity Verification
* AES Symmetric Encryption
* PBKDF2 Key Derivation
* RSA Public-Key Cryptography
* Hybrid Encryption

## Author

Gopichand V S
