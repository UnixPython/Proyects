import logging
import oqs
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.x25519 import (
    X25519PrivateKey,
    X25519PublicKey,
)
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.exceptions import InternalError, UnsupportedAlgorithm

logger = logging.getLogger(__name__)
INFO = b"HybriVault hybrid KEM v1"

def hkdf(ss_x: bytes, ss_pq: bytes) -> bytes:
    """Derivacion de llave"""
    return HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=INFO,
    ).derive(ss_x + ss_pq)


def server_keygen():
    try:
        priv = X25519PrivateKey.generate()
        pub_bytes = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
        with oqs.KeyEncapsulation("ML-KEM-768") as kem:
            kem_pub = kem.generate_keypair()
            kem_sec = kem.export_secret_key()
            return priv, pub_bytes, kem_pub, kem_sec
    except UnsupportedAlgorithm as e:
        print(f"Error: El algoritmo X25519 no está soportado en este entorno. {e}")
    except InternalError as e:
        print(f"Error interno de OpenSSL al generar la clave: {e}")
    except ValueError as e:
        print(f"Error de valor o formato inválido en los datos de la clave: {e}")


def client_encap(client: bytes, server_pub: bytes) :
    client_priv = X25519PrivateKey.generate()
    server_priv = client_priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    ss_x = client_priv.exchange(X25519PublicKey.from_public_bytes(client))
    try:
        with oqs.KeyEncapsulation("ML-KEM-768") as kem:
            ct, ss_pq = kem.encap_secret(server_pub)
            key_hkdf = hkdf(ss_x, ss_pq)
            return ct, key_hkdf, server_priv
    except ValueError:
        print("Error de intercambio.")
