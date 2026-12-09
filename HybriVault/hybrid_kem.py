"""HybriVault - KEM híbrido X25519 + ML-KEM-768."""

import logging

import oqs
from cryptography.exceptions import AlreadyFinalized
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

logger = logging.getLogger(__name__)

def oqs_param():
    """Genera claves ML-KEM y retorna pk, ct, ss."""
    with oqs.KeyEncapsulation("ML-KEM-768") as kem:
        pk_pq = kem.generate_keypair()
        ct_pq, ss_pq = kem.encap_secret(pk_pq)
        return pk_pq, ct_pq, ss_pq

def hkdf(ss_pq: bytes):
    """Deriva la llave final combinando X25519 + ML-KEM."""
    info = input("Mensage de ejemplo: ").encode()
    x25519_priv = X25519PrivateKey.generate()
    x25519_pub = x25519_priv.public_key()
    ss_classical = x25519_priv.exchange(x25519_pub)

    try:
        return HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=info,
        ).derive(ss_classical + ss_pq)
    except AlreadyFinalized:
        print("Fallo inesperado en la derivación.")
        logger.error("Derivación fallida.")
        raise

def main():
    """Punto de entrada del programa."""
    _, _, ss_pq = oqs_param()
    llave_final = hkdf(ss_pq)
    print("Llave final:", llave_final.hex())

if __name__ == "__main__":
    main()
