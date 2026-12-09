"""Modulo para firmar mensajes con ML-DSA-65 post-cuantico."""
import logging
import oqs

logger = logging.getLogger(__name__)

def encrypt_oqs(mess: bytes) -> tuple[bytes, bytes, bool]:
    """Firma un mensaje con ML-DSA-65.

    Args:
        mess: Mensaje en bytes a firmar.

    Returns:
        Una tupla con (firma, llave_publica, es_valida).
    """
    try:
        nist = "ML-DSA-65"

        with oqs.Signature(nist) as signer, oqs.Signature(nist) as verf:
            print(f"Detalles de asignatura: {signer}")

            # Genera llave post cuantica
            # Siempre usar misma variable
            gen = signer.generate_keypair()
            print("Key: ", gen)

            # Crea firma al mensaje
            signature = signer.sign(mess)

            # Verificacion post cuantica
            verify = verf.verify(mess, signature, gen)
            print(f"Verificacion: {verify}")

            return signature, gen, verify

    except KeyboardInterrupt:
        print("Proceso cancelado.")
        logger.info("El usuario cancelo el proceso.")
        return b"", b"", False

    except ValueError:
        print("Error inesperado.")
        logger.error("Error de valor en ML-DSA.")
        return b"", b"", False
