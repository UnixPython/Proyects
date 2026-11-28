"""Módulo de derivación de clave mediante ECDHE y HKDF."""
import logging
import getpass
from cryptography.exceptions import InvalidKey, AlreadyFinalized
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.asymmetric import ec
from logger import base

logger = logging.getLogger(__name__)

#input derive
key = getpass.getpass("Input key:   ")
utfs = key.encode("utf-8")

#generate keys
efimera_priv = ec.generate_private_key(ec.SECP256R1())
efimera_pub  = efimera_priv.public_key()

#peer exchange
shared_secret = efimera_priv.exchange(ec.ECDH(), efimera_pub)

@base
def derive_key(shared_secret):
    """Deriva una clave simétrica de 32 bytes desde el shared secret ECDH."""
    try:
        return HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=utfs,
        ).derive(shared_secret)
    except InvalidKey:
        print("Key invalidada. Revisar parametros.")
    except AlreadyFinalized:
        print("Fallo inesperado en la derivación de la clave.")
