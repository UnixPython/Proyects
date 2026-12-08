"""Módulo ML-KEM."""

import logging
import oqs
from exceptions import InvalidGen
                                                                       #globals
logger = logging.getLogger(__name__)
ML = "ML-KEM-768"

def generate():
    """Genera claves."""
    try:
        with oqs.KeyEncapsulation(ML) as client:
            with oqs.KeyEncapsulation(ML) as server:
                public = client.generate_keypair()
                cipher, _shared = server.encap_secret(public)
                shared_client = client.decap_secret(cipher)
                logger.info("Key generate successfully!")
                return shared_client
    except InvalidGen as e:
        print("Generación invalida.")
        logger.warning("Invalid generation keys")
        e.add_note("""
        Please install: pip install liboqs-python.
        compiler:

            git clone --depth=1 https://github.com/open-quantum-safe/liboqs
            cmake -S liboqs -B liboqs/build -DBUILD_SHARED_LIBS=ON
            cmake --build liboqs/build --parallel 8
            cmake --build liboqs/build --target install

        config: export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/usr/local/lib""")
        raise
