====================================================
HybriVault — Distribución de archivos por entorno
====================================================

----------------------------------------------------
VPS (Oracle Cloud, 1GB RAM, Python 3.14)
----------------------------------------------------

Librerías instaladas:
  - liboqs + liboqs-python  (ML-KEM, ML-DSA)
  - cryptography            (X25519, HKDF)
  - pytest                  (tests)

Archivos a desarrollar aquí:

  ml_kem.py
    KeyGen, encapsulación y decapsulación con ML-KEM-512/768/1024

  hybrid_kem.py
    Combina X25519 + ML-KEM-768 con HKDF-SHA256

  ml_dsa.py
    KeyGen, firma y verificación con ML-DSA-44/65/87

  key_serialization.py
    Serializar/deserializar claves a bytes y hex

  timing_attack.py
    Demostración de ataque por tiempo con comparación vulnerable

  aes_vulnerable.py
    AES con comparación insegura (== directo)

  constant_time.py
    Mitigación con hmac.compare_digest

  tests/test_ml_kem.py
  tests/test_ml_dsa.py
  tests/test_timing_attack.py
  tests/test_constant_time.py
  tests/conftest.py

Total: 10 archivos .py + tests


----------------------------------------------------
Google Colab (Python 3.11, 12GB RAM)
----------------------------------------------------

Librerías a instalar en Colab:
  !pip install tenseal concrete-python zksnake

Archivos a desarrollar aquí:

  groth16_demo.py
    Circuito R1CS con zksnake, prove y verify (ZKP)

  ckks_basic.py
    Suma y multiplicación de vectores cifrados con TenSEAL CKKS

  bfv_basic.py
    Operaciones con enteros exactos cifrados con TenSEAL BFV

  basic_function.py
    Función Python compilada a FHE con Concrete/TFHE

  tests/test_groth16.py
  tests/test_tenseal_ckks.py

Total: 6 archivos .py + tests


----------------------------------------------------
Resumen
----------------------------------------------------

  VPS     → PQC (ML-KEM, ML-DSA) + Side-channel
  Colab   → ZKP (Groth16) + FHE (TenSEAL, Concrete)

  El repositorio es uno solo en GitHub (HybriVault).
  Desarrollas en el entorno que corresponde y haces
  git push desde cada uno. El repo queda completo.

----------------------------------------------------
Comando para activar venv en VPS siempre
----------------------------------------------------

  source /home/ubuntu/vps/venv/bin/activate

Y para correr python con el venv desde fuera:

  /home/ubuntu/vps/venv/bin/python3 script.py

====================================================
