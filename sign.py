"""Sign packs.yaml: write packs.yaml.sig, the Ed25519 signature over the file's exact bytes, as base64 text.

The private key comes from the environment variable CATALOG_SIGNING_KEY (the raw 32-byte key as base64 text) and is never
written or printed. The matching public key is printed, so it can be compared with the one the app ships.

    python sign.py            sign, and say which public key verifies it
"""

import base64
import os
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

LIST, SIGNATURE, VARIABLE = Path("packs.yaml"), Path("packs.yaml.sig"), "CATALOG_SIGNING_KEY"


def main() -> None:
    try:
        raw = base64.b64decode("".join(os.environ.get(VARIABLE, "").split()), validate=True)
    except ValueError:
        raw = b""
    if len(raw) != 32:
        sys.exit(f"{VARIABLE} is missing, or is not a raw 32-byte Ed25519 private key as base64 text")
    key = Ed25519PrivateKey.from_private_bytes(raw)
    content = LIST.read_bytes()
    signature = key.sign(content)
    key.public_key().verify(signature, content)
    SIGNATURE.write_text(base64.b64encode(signature).decode("ascii") + "\n", encoding="ascii")
    public = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    print(f"{SIGNATURE} written. It verifies with the public key {base64.b64encode(public).decode('ascii')}")


if __name__ == "__main__":
    main()
