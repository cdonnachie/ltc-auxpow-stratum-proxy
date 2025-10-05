import hashlib
from hashlib import sha256, scrypt as hashlib_scrypt


def dsha256(b: bytes) -> bytes:
    return sha256(sha256(b).digest()).digest()


def sha3d(b: bytes) -> bytes:
    return hashlib.sha3_256(hashlib.sha3_256(b).digest()).digest()


def scrypt_pow(header80: bytes) -> bytes:
    """Scrypt proof-of-work hash for Litecoin/Dogecoin/Meowcoin.
    
    Uses scrypt(N=1024, r=1, p=1) as used by Litecoin and its merge-mined coins.
    """
    if len(header80) != 80:
        raise ValueError(f"Header must be 80 bytes, got {len(header80)}")
    
    # Scrypt parameters used by Litecoin: N=1024, r=1, p=1
    h = hashlib_scrypt(header80, salt=header80, n=1024, r=1, p=1, dklen=32)
    if not isinstance(h, (bytes, bytearray)) or len(h) != 32:
        raise ValueError("scrypt returned invalid digest")
    return bytes(h)
