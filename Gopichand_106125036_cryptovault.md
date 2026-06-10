# Stage 1: Caesar Lock

## Objective

Implement a Caesar cipher that can encrypt and decrypt text files using a user-specified shift value.

## How It Works

Each alphabetic character is shifted by a fixed number of positions in the alphabet. For example, with shift = 3:

A → D

B → E

X → A

The cipher wraps around after Z.

## Sample Run

Original Text:

Hello World

Encrypted Text (shift = 3):

Khoor Zruog

Decrypted Text:

Hello World

## Frequency Analysis

The given ciphertext was attacked without knowing the key. Since English letters have predictable frequencies, likely shifts were tested and ranked.

Ciphertext:

Wkh txlfn eurzq ira mxpsv ryhu wkh odcb grj.
Fubswrjudskb lv wkh duw ri zulwlqj dqg vroylqj frghv.

Correct Plaintext:

The quick brown fox jumps over the lazy dog.
Cryptography is the art of writing and solving codes.

The top 3 Plainly texts are:
1) Jxu gkysa rhemd ven zkcfi eluh jxu bqpo tew. Shofjewhqfxo yi jxu qhj ev mhyjydw qdt ieblydw setui
2) Ymj vznhp gwtbs ktc ozrux tajw ymj qfed itl. Hwduytlwfumd nx ymj fwy tk bwnynsl fsi xtqansl htijx
3) Ftq cguow ndaiz raj vgybe ahqd ftq xmlk pas. Odkbfasdmbtk ue ftq mdf ar idufuzs mzp eaxhuzs oapqe

### The code used for checking frequency analysis is:

from collections import Counter

letters = [c.lower() for c in ciphertext if c.isalpha()]
most_common = Counter(letters).most_common(1)[0][0]

for guess in ['e', 't', 'a']:
    shift = (ord(most_common) - ord(guess)) % 26

    print("\nAssuming", most_common, "maps to", guess)
    print(caesar_decrypt(ciphertext, shift))

## Why Caesar Cipher Is Weak

The Caesar cipher has only 26 possible keys. An attacker can try all shifts quickly. It also preserves letter frequency patterns, making frequency analysis effective.


# Stage 2: Hash Guard

## Objective

The Caesar cipher implemented in Stage 1 provides confidentiality by hiding the contents of the file. However, it does not provide any way to detect whether the encrypted file has been modified.

To address this issue, I added SHA-256 hashing for integrity verification.

## Implementation

Before encrypting a file, the program computes the SHA-256 hash of the original plaintext.

```text
Plaintext File
      ↓
Generate SHA-256 Hash
      ↓
Encrypt Using Caesar Cipher
      ↓
Store Hash + Ciphertext
```

The hash is stored along with the encrypted data in the output file.

During decryption, the ciphertext is decrypted back into plaintext. A new SHA-256 hash is then generated from the decrypted plaintext and compared with the stored hash.

```text
Encrypted File
      ↓
Extract Stored Hash
      ↓
Decrypt Ciphertext
      ↓
Generate New Hash
      ↓
Compare Hashes
```

If both hashes match, the file integrity is verified. Otherwise, the program reports that the file may have been tampered with.

## Testing

I encrypted a sample text file and verified that decryption produced a matching hash.

Next, I manually modified one character in the encrypted file and attempted decryption again. The computed hash no longer matched the stored hash, and the program correctly displayed a tampering warning.

## Security Benefit

Hashing provides integrity.

Encryption prevents unauthorized users from reading data, while hashing helps detect whether the data has been modified.

Without hashing, an attacker could alter the encrypted file and the receiver would have no reliable way to detect the modification.

## Limitations

Although SHA-256 detects accidental or malicious modifications, this implementation is still not fully secure.

The hash itself is stored inside the encrypted file without protection. An attacker who can modify the encrypted file could also generate a new hash and replace the original one.

For example:

1. Attacker changes the ciphertext.
2. Attacker computes a new SHA-256 hash.
3. Attacker replaces the stored hash with the new hash.

The integrity check would then pass even though the file was modified.

Therefore, hashing alone does not guarantee authenticity. A stronger solution would use a keyed integrity mechanism such as HMAC or authenticated encryption.

Another limitation is that the underlying encryption algorithm is still the Caesar cipher, which remains vulnerable to brute-force attacks and frequency analysis.

## Conclusion

Stage 2 improves the system by adding integrity verification through SHA-256 hashing. The program can now detect accidental corruption or simple tampering of encrypted files. However, the Caesar cipher remains weak, and the stored hash can still be forged by an attacker. These limitations motivate the transition to AES encryption in Stage 3.


# Stage 3: AES Upgrade

## Objective

The Caesar cipher used in previous stages is insecure because it has a very small key space and is vulnerable to brute-force attacks and frequency analysis. In this stage, I replaced it with AES-256-CBC to provide strong encryption for any file type.

## Implementation

* AES-256-CBC was used for encryption and decryption.
* The AES key was derived from a user password using PBKDF2.
* A random 16-byte salt was generated for key derivation.
* A random 16-byte IV was generated for each encryption.
* The SHA-256 integrity verification from Stage 2 was retained.
* Files were processed in binary mode, allowing encryption of text files, images, PDFs, and other file formats.

The encrypted file stores:

```text
[SALT][IV][HASH][CIPHERTEXT]
```

## Security Benefits

* AES-256 provides strong confidentiality.
* PBKDF2 strengthens password-based encryption by making brute-force attacks slower.
* The salt ensures that the same password does not always generate the same AES key.
* The IV ensures that encrypting the same file twice produces different ciphertext.
* SHA-256 detects accidental or malicious modifications to the decrypted file.

## Limitations

The stored hash is not authenticated. An attacker who can modify both the ciphertext and hash could potentially bypass the integrity check. Modern systems typically use authenticated encryption such as AES-GCM.

## What Goes Wrong If the IV Is Reused?

Reusing the same IV with the same key can reveal patterns in encrypted data and weaken confidentiality. Therefore, a new random IV must be generated for every encryption.

## What Does PBKDF2 Add That a Plain Hash Does Not?

PBKDF2 uses a salt and many iterations to slow down password-guessing attacks. A plain hash is much faster to compute and therefore easier to brute force.

## Conclusion

Stage 3 upgraded CryptoVault from a simple educational cipher to a practical encryption system by introducing AES-256-CBC, PBKDF2, salts, and IVs while maintaining integrity verification through SHA-256.

# Stage 4: RSA Key Exchange

## Objective

In Stage 3, encryption relied on a password to generate the AES key. This creates a key-sharing problem because the password must be communicated securely between users. To solve this issue, I implemented RSA public-key cryptography and a hybrid encryption system.

## Implementation

* Generated a 2048-bit RSA key pair consisting of:

  * `public.pem`
  * `private.pem`
* A random 256-bit AES key is generated for every encryption.
* The file is encrypted using AES-256-CBC.
* The AES key is encrypted using the RSA public key with OAEP padding.
* The encrypted file stores:

```text
[RSA Encrypted AES Key]
[IV]
[SHA-256 Hash]
[Ciphertext]
```

* During decryption, the RSA private key recovers the AES key, which is then used to decrypt the file.
* The SHA-256 integrity check from previous stages is retained.

## Security Benefits

* The AES key never needs to be shared directly.
* Anyone can encrypt using the public key.
* Only the holder of the private key can decrypt the AES key and recover the file.
* RSA solves the secure key distribution problem while AES provides fast file encryption.

## Testing

### Correct Key Pair

Encryption and decryption were performed using the matching RSA key pair.

Result:

```text
Integrity Verified
Decrypted Successfully
```

### Wrong Private Key

A new RSA key pair was generated and used for decryption.

Result:

```text
Wrong private key or corrupted file
```

This confirms that only the correct private key can recover the AES key.

## Why Not Encrypt the Entire File with RSA?

RSA is computationally expensive and can only encrypt small amounts of data efficiently. Encrypting large files directly with RSA would be slow and impractical.

AES is much faster and is designed for bulk data encryption.

## How This Relates to HTTPS

Modern protocols such as HTTPS use a similar hybrid approach:

* Public-key cryptography is used to securely exchange a secret key.
* Symmetric encryption is used to encrypt the actual data.

Similarly, CryptoVault uses RSA to protect the AES key and AES to protect the file contents.

## Conclusion

Stage 4 completes CryptoVault by introducing public-key cryptography and hybrid encryption. RSA provides secure key exchange while AES provides efficient file encryption, resulting in a practical design similar to those used in real-world secure communication systems.
