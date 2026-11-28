"""Módulo de derivación de clave mediante ECDHE y HKDF."""
import logging
import getpass
from cryptography.exceptions import AlreadyFinalized
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.asymmetric import ec
from logger import base

logger = logging.getLogger(__name__)


@base
def derive_key():
    """Deriva una clave simétrica de 32 bytes desde el shared secret ECDH."""
    key = getpass.getpass("Input key:   ")
    utfs = key.encode("utf-8")

    efimera_priv = ec.generate_private_key(ec.SECP256R1())
    efimera_pub  = efimera_priv.public_key()
    shared_secret = efimera_priv.exchange(ec.ECDH(), efimera_pub)

    try:
        return HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=utfs,
        ).derive(shared_secret)
    except AlreadyFinalized:
        logger.error("Fallo inesperado en la derivación de la clave.")
        raise
