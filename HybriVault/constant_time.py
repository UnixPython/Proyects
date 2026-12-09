import hmac

def compare(a: bytes, b: bytes) -> bool:
    return hmac.compare_digest(a, b)

def verify_mac(expected_mac: bytes, received_mac: bytes) -> bool:
    return hmac.compare_digest(expected_mac, received_mac)

def verify_token(expected_token: str, received_token: str) -> bool:
    return hmac.compare_digest(expected_token, received_token)
