"""Encrypt the private page source so it can be unlocked in the browser.

Usage:
  PRIVATE_PASSWORD='...' python3 scripts/encrypt-protected.py

Reads protected-src/index.html (git-ignored) and writes
docs/assets/protected/content.json, which the /private/ page decrypts with
PBKDF2-SHA256 + AES-256-GCM (the same parameters WebCrypto uses in the browser).
"""
import base64
import json
import os
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

SOURCE = os.path.join(os.path.dirname(__file__), '..', 'protected-src', 'index.html')
OUTPUT = os.path.join(os.path.dirname(__file__), '..', 'docs', 'assets', 'protected', 'content.json')
ITERATIONS = 310000

password = os.environ.get('PRIVATE_PASSWORD', '')
if not password:
    sys.exit('Set PRIVATE_PASSWORD in the environment before running.')

with open(SOURCE, 'rb') as f:
    plaintext = f.read()

salt = os.urandom(16)
iv = os.urandom(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITERATIONS).derive(password.encode('utf-8'))
ciphertext = AESGCM(key).encrypt(iv, plaintext, None)  # includes the GCM auth tag

payload = {
    'v': 1,
    'iterations': ITERATIONS,
    'salt': base64.b64encode(salt).decode('ascii'),
    'iv': base64.b64encode(iv).decode('ascii'),
    'data': base64.b64encode(ciphertext).decode('ascii'),
}
with open(OUTPUT, 'w', encoding='utf-8') as f:
    json.dump(payload, f)
print('Wrote', os.path.normpath(OUTPUT))
