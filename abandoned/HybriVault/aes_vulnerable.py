"""Módulo con verificación vulnerable a timing attacks."""
import logging
import os
import time

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from view import base

logger = logging.getLogger(__name__)


@base
def verify_vulnerable(expected: bytes, received: bytes) -> bool:
    """Compara dos secretos byte a byte con salida temprana."""
    if len(expected) != len(received):
        logger.debug("Longitud distinta: %d vs %d", len(expected), len(received))
        return False
    for i, (a, b) in enumerate(zip(expected, received)):
        if a != b:
            logger.debug("Falla en el byte %d", i)
            return False
        time.sleep(0.0001)
    logger.debug("Verificación correcta")
    return True


def aes():
    """Cifra un mensaje con AES-GCM."""
    try:
        key = AESGCM.generate_key(bit_length=256)
        aesgcm = AESGCM(key)
        nonce = os.urandom(12)
        plaintext = b"mensaje secreto"
        aad = b"metadatos-autenticados"
        ciphertext = aesgcm.encrypt(nonce, plaintext, aad)
        return ciphertext
    except ValueError:
        logger.exception("Error inesperado.")
        raise
