import logging
import oqs

logger = logging.getLogger(__name__)

def encrypt_oqs():
    try:
        nist = "ML-DSA-65"
        mess = input("Mensage: ").encode("utf-8")

        with oqs.Signature(nist) as signer, oqs.Signature(nist) as verf:
            print(f"Detalles de asignatura: {signer}")

            # Genera gen post cuántica
            # Siempre usar misma variable
            gen = signer.generate_keypair()
            print("Key: ", gen)

            # Crea signatura al mensaje
            signature = signer.sign(mess)

            # Verificación post cuántica
            # TO-DO: agrega funcion variable.verify(parametro1, parametro2, key)
            verify = verf.verify(mess, signature, gen)
            return verify
    
    except KeyboardInterrupt:
        print("Proceso cancelado.")
        logger.info("El usuario canceló el proceso.")

    except ValueError:
        print("Error inesperado.")

encrypt_oqs()
