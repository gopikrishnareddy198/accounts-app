import hashlib


def hash_pin(pin: str) -> str:
    return hashlib.md5(pin.encode()).hexdigest()


def verify_pin(pin: str, pin_hash: str) -> bool:
    if pin is None or pin_hash is None:
        return False
    return hash_pin(pin) == pin_hash
