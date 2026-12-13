# Proyecto 3 — Criptografía Post-Cuántica, Side-Channels y Nuevos Paradigmas

Este proyecto implementa, en Python, los cuatro bloques de criptografía avanzada del Proyecto 3: algoritmos post-cuánticos estandarizados por NIST, ataques de canal lateral con sus contramedidas, pruebas de conocimiento cero y cifrado homomórfico completo.

---

## Índice

1. [¿Qué necesito instalar?](#1-qué-necesito-instalar)
2. [¿Cómo instalo el proyecto?](#2-cómo-instalo-el-proyecto)
3. [Bloque 1 — ML-KEM: intercambio de claves post-cuántico](#3-bloque-1--ml-kem-intercambio-de-claves-post-cuántico)
4. [Bloque 1 — ML-DSA: firma digital post-cuántica](#4-bloque-1--ml-dsa-firma-digital-post-cuántica)
5. [Bloque 1 — Hybrid KEM: transición segura](#5-bloque-1--hybrid-kem-transición-segura)
6. [Bloque 1 — Serialización de claves](#6-bloque-1--serialización-de-claves)
7. [Bloque 2 — Timing Attack: el ataque](#7-bloque-2--timing-attack-el-ataque)
8. [Bloque 2 — Constant-Time: la contramedida](#8-bloque-2--constant-time-la-contramedida)
9. [Bloque 2 — Power Analysis y contramedidas adicionales](#9-bloque-2--power-analysis-y-contramedidas-adicionales)
10. [Bloque 3 — Zero-Knowledge Proofs con Groth16](#10-bloque-3--zero-knowledge-proofs-con-groth16)
11. [Bloque 3 — PlonK y Circom](#11-bloque-3--plonk-y-circom)
12. [Bloque 4 — FHE con TenSEAL (CKKS y BFV)](#12-bloque-4--fhe-con-tenseal-ckks-y-bfv)
13. [Bloque 4 — FHE con Concrete (TFHE compiler)](#13-bloque-4--fhe-con-concrete-tfhe-compiler)
14. [Tests](#14-tests)
15. [Referencias](#15-referencias)

---

## 1. ¿Qué necesito instalar?

Antes de instalar el proyecto, el sistema necesita tres herramientas:

**CMake** — el compilador de liboqs (C) lo requiere:
```bash
# Ubuntu / Debian
sudo apt install cmake gcc

# macOS
brew install cmake
```

**Rust** — zksnake usa extensiones nativas vía maturin:
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
source "$HOME/.cargo/env"
```

**Python 3.10 o superior.**

---

## 2. ¿Cómo instalo el proyecto?

```bash
git clone https://github.com/<usuario>/proyecto3.git
cd proyecto3

python3 -m venv .venv
source .venv/bin/activate

pip install -U pip wheel setuptools
pip install -r requirements.txt
```

**`requirements.txt`** — librerías que usa el proyecto:

```text
# PQC: ML-KEM, ML-DSA, SLH-DSA
liboqs-python>=0.11.0

# FHE vectores: CKKS, BFV
tenseal>=0.3.14

# FHE compilador: TFHE
concrete-python>=2.5.0

# ZKP: Groth16, PlonK
zksnake>=0.1.0

# Criptografía general: X25519, HKDF, AES-GCM, hmac
cryptography>=42.0.0

# Matemática y análisis para demos y notebooks
numpy>=1.26.0
matplotlib>=3.8.0
scipy>=1.12.0

# Tests
pytest>=8.0.0
pytest-cov>=5.0.0

# Notebooks
jupyterlab>=4.0.0
```

> Si la instalación de liboqs falla, compilarlo manualmente:
> ```bash
> git clone --depth=1 https://github.com/open-quantum-safe/liboqs
> cmake -S liboqs -B liboqs/build -DBUILD_SHARED_LIBS=ON
> cmake --build liboqs/build --parallel 4
> cmake --install liboqs/build
> ```

---

## 3. Bloque 1 — ML-KEM: intercambio de claves post-cuántico

**Archivo:** `src/pqc/kem/ml_kem.py`

**Para qué sirve:** ML-KEM (*Module-Lattice-Based Key Encapsulation Mechanism*, FIPS 203) es el reemplazo post-cuántico de Diffie-Hellman y RSA para el intercambio de claves. Permite que dos partes, sin haberse comunicado antes, establezcan un secreto compartido que solo ellos conocen, incluso si un atacante con computadora cuántica escucha la comunicación.

**Por qué no sirve RSA/ECDH:** el Algoritmo de Shor factoriza el módulo de RSA y resuelve el logaritmo discreto de ECC en tiempo polinomial en una computadora cuántica. ML-KEM se basa en el problema Module-LWE, que no tiene algoritmo cuántico eficiente conocido.

**Parameter sets disponibles:**

| Parameter Set | Seguridad NIST | Uso recomendado |
|---------------|----------------|-----------------|
| ML-KEM-512 | Categoría 1 (≈ AES-128) | Dispositivos con recursos limitados |
| ML-KEM-768 | Categoría 3 (≈ AES-192) | Uso general — recomendado por defecto |
| ML-KEM-1024 | Categoría 5 (≈ AES-256) | Alta seguridad a largo plazo |

**Fuente del ejemplo:** [`liboqs-python/examples/kem.py`](https://github.com/open-quantum-safe/liboqs-python/blob/main/examples/kem.py)

```python
# src/pqc/kem/ml_kem.py

import logging
from pprint import pformat
from sys import stdout
import oqs

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler(stdout))

logger.info("liboqs version: %s", oqs.oqs_version())
logger.info("liboqs-python version: %s", oqs.oqs_python_version())
logger.info(
    "Enabled KEM mechanisms:\n%s",
    pformat(oqs.get_enabled_kem_mechanisms(), compact=True),
)

# ─── Flujo básico: KeyGen → Encaps → Decaps ───
kemalg = "ML-KEM-768"

with oqs.KeyEncapsulation(kemalg) as client:
    with oqs.KeyEncapsulation(kemalg) as server:
        logger.info("Key encapsulation details:\n%s", pformat(client.details))

        # 1. KeyGen: el cliente genera su par de claves
        public_key_client = client.generate_keypair()

        # 2. Encaps: el servidor encapsula un secreto con la clave pública del cliente
        #    Produce: ciphertext (enviado al cliente) + shared_secret (queda en server)
        ciphertext, shared_secret_server = server.encap_secret(public_key_client)

        # 3. Decaps: el cliente desencapsula el ciphertext y recupera el mismo secreto
        shared_secret_client = client.decap_secret(ciphertext)

        logger.info(
            "Shared secrets coincide: %s",
            shared_secret_client == shared_secret_server,
        )

# ─── Variante: KeyGen determinista con seed (reproducible) ───
seed = b"This is a 64-byte seed for key generation" + b"\x00" * 23

with oqs.KeyEncapsulation(kemalg) as client:
    with oqs.KeyEncapsulation(kemalg) as server:
        # generate_keypair_seed produce siempre el mismo keypair con el mismo seed
        public_key_client = client.generate_keypair_seed(seed)

        ciphertext, shared_secret_server = server.encap_secret(public_key_client)
        shared_secret_client = client.decap_secret(ciphertext)

        logger.info(
            "Shared secrets coincide (seed): %s",
            shared_secret_client == shared_secret_server,
        )
```

---

## 4. Bloque 1 — ML-DSA: firma digital post-cuántica

**Archivo:** `src/pqc/signatures/ml_dsa.py`

**Para qué sirve:** ML-DSA (*Module-Lattice-Based Digital Signature Algorithm*, FIPS 204) es el reemplazo post-cuántico de ECDSA y RSA-PSS para firmas digitales. Permite autenticar el origen de un mensaje y garantizar que no fue alterado, incluso contra un atacante con computadora cuántica.

**Parameter sets disponibles:**

| Parameter Set | Seguridad NIST | Tamaño firma | Tamaño clave pública |
|---------------|----------------|-------------|----------------------|
| ML-DSA-44 | Categoría 2 | 2 420 bytes | 1 312 bytes |
| ML-DSA-65 | Categoría 3 | 3 309 bytes | 1 952 bytes |
| ML-DSA-87 | Categoría 5 | 4 627 bytes | 2 592 bytes |

**Fuente del ejemplo:** [`liboqs-python/examples/sig.py`](https://github.com/open-quantum-safe/liboqs-python/blob/main/examples/sig.py)

```python
# src/pqc/signatures/ml_dsa.py

import logging
from pprint import pformat
from sys import stdout
import oqs

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler(stdout))

logger.info("liboqs version: %s", oqs.oqs_version())
logger.info("liboqs-python version: %s", oqs.oqs_python_version())
logger.info(
    "Enabled signature mechanisms:\n%s",
    pformat(oqs.get_enabled_sig_mechanisms(), compact=True),
)

message = b"This is the message to sign"

# ─── Flujo: KeyGen → Sign → Verify ───
sigalg = "ML-DSA-65"

with oqs.Signature(sigalg) as signer, oqs.Signature(sigalg) as verifier:
    logger.info("Signature details:\n%s", pformat(signer.details))

    # 1. KeyGen: el firmante genera su par de claves
    signer_public_key = signer.generate_keypair()

    # Opcional: exportar clave secreta para reutilización posterior
    # secret_key = signer.export_secret_key()
    # signer = oqs.Signature(sigalg, secret_key)   # re-instanciar con la misma clave

    # 2. Sign: el firmante firma el mensaje con su clave secreta
    signature = signer.sign(message)

    # 3. Verify: cualquiera con la clave pública puede verificar
    is_valid = verifier.verify(message, signature, signer_public_key)
    logger.info("Valid signature? %s", is_valid)
```

---

## 5. Bloque 1 — Hybrid KEM: transición segura

**Archivo:** `src/pqc/kem/hybrid_kem.py`

**Para qué sirve:** durante la transición de algoritmos clásicos a post-cuánticos, existe incertidumbre en ambos lados: los algoritmos clásicos son vulnerables a computadoras cuánticas, pero los post-cuánticos son más nuevos y menos auditados. El Hybrid KEM combina X25519 (clásico) con ML-KEM-768 (post-cuántico): el secreto final es seguro mientras **al menos uno** de los dos esquemas lo sea.

**Patrón:** `SS_final = HKDF(SS_x25519 || SS_mlkem, info="hybrid-kem-v1")`

```python
# src/pqc/kem/hybrid_kem.py

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
import oqs

# ─── Lado clásico: X25519 (ECDH efímero) ───
x25519_priv = X25519PrivateKey.generate()
x25519_pub  = x25519_priv.public_key()
ss_classical = x25519_priv.exchange(x25519_pub)

# ─── Lado post-cuántico: ML-KEM-768 ───
with oqs.KeyEncapsulation("ML-KEM-768") as kem:
    pk_pq = kem.generate_keypair()
    ct_pq, ss_pq = kem.encap_secret(pk_pq)   # ss_pq: shared secret PQC

# ─── Combinación: HKDF sobre la concatenación de ambos secretos ───
# El resultado tiene 32 bytes (256 bits) listos para usar con AES-256-GCM
combined_key = HKDF(
    algorithm=hashes.SHA256(),
    length=32,
    salt=None,
    info=b"hybrid-kem-v1",
).derive(ss_classical + ss_pq)
```

**Referencia de producción:** [`aws-samples/sample-post-quantum-tls-python`](https://github.com/aws-samples/sample-post-quantum-tls-python)

---

## 6. Bloque 1 — Serialización de claves

**Archivo:** `src/pqc/utils/key_serialization.py`

**Para qué sirve:** las claves PQC son arreglos de bytes crudos. Este archivo provee funciones para guardarlas en disco y cargarlas entre sesiones, y para convertirlas a base64 cuando se transmiten como texto (JSON, HTTP headers).

```python
# src/pqc/utils/key_serialization.py

import base64
from pathlib import Path

def save_key(key: bytes, path: str) -> None:
    # Escribe los bytes de la clave en un archivo binario
    Path(path).write_bytes(key)

def load_key(path: str) -> bytes:
    # Lee los bytes de la clave desde un archivo binario
    return Path(path).read_bytes()

def to_base64(key: bytes) -> str:
    # Convierte la clave a string base64 (para JSON, headers, etc.)
    return base64.b64encode(key).decode("ascii")

def from_base64(encoded: str) -> bytes:
    # Convierte un string base64 de vuelta a bytes
    return base64.b64decode(encoded.encode("ascii"))
```

---

## 7. Bloque 2 — Timing Attack: el ataque

**Archivo:** `src/side_channel/attacks/timing_attack.py`

**Para qué sirve:** demostrar que comparar secretos con el operador `==` de Python filtra información. Python evalúa `==` sobre bytes con un bucle que termina en el primer byte diferente (*early-exit*). Midiendo el tiempo de respuesta con suficientes muestras, un atacante puede reconstruir el secreto byte a byte.

**Proyecto de referencia completo:** [`deviant101/side-channel-attacks-countermeasures`](https://github.com/deviant101/side-channel-attacks-countermeasures)

```python
# src/side_channel/attacks/timing_attack.py

import time
import statistics
import logging

logger = logging.getLogger(__name__)

# ─── Función vulnerable que se va a atacar ───
def compare_vulnerable(secret: bytes, attempt: bytes) -> bool:
    """
    Compara byte a byte y termina en el primer byte diferente.
    El tiempo de ejecución crece con cada byte correcto del intento.
    """
    if len(secret) != len(attempt):
        return False
    for a, b in zip(secret, attempt):
        if a != b:
            return False   # ← aquí termina: revela posición del primer error
    return True


def measure_timing(secret: bytes, attempt: bytes, samples: int = 1000) -> float:
    """
    Mide el tiempo medio en nanosegundos que tarda compare_vulnerable
    en comparar secret con attempt, promediando N muestras.
    """
    times = []
    for _ in range(samples):
        start = time.perf_counter_ns()
        compare_vulnerable(secret, attempt)
        elapsed = time.perf_counter_ns() - start
        times.append(elapsed)
    return statistics.mean(times)


def run_attack(secret: bytes) -> bytes:
    """
    Reconstruye el secreto byte a byte midiendo tiempos.
    Por cada posición, el byte que tarda más es el correcto.
    Solo funciona contra compare_vulnerable, no contra compare_digest.
    """
    recovered = bytearray()

    for position in range(len(secret)):
        best_byte = 0
        best_time = 0.0

        for candidate in range(256):
            attempt = bytes(recovered) + bytes([candidate]) + b"\x00" * (len(secret) - position - 1)
            t = measure_timing(secret, attempt, samples=200)

            if t > best_time:
                best_time = t
                best_byte = candidate

        recovered.append(best_byte)
        logger.info("Posición %d: 0x%02x", position, best_byte)

    return bytes(recovered)
```

---

## 8. Bloque 2 — Constant-Time: la contramedida

**Archivo:** `src/side_channel/countermeasures/constant_time.py`

**Para qué sirve:** `hmac.compare_digest` de la stdlib de Python compara dos secuencias de bytes en tiempo constante respecto al contenido: siempre recorre todos los bytes independientemente de cuándo encuentra una diferencia. Esto elimina la correlación entre el tiempo de respuesta y el contenido del secreto.

**Documentación oficial Python:** [`docs.python.org/3/library/hmac.html#hmac.compare_digest`](https://docs.python.org/3/library/hmac.html#hmac.compare_digest)

```python
# src/side_channel/countermeasures/constant_time.py

import hmac
import logging

logger = logging.getLogger(__name__)


def compare_ct(a: bytes, b: bytes) -> bool:
    """
    Compara a y b en tiempo constante respecto al contenido.
    Siempre recorre todos los bytes; no termina antes si encuentra diferencia.
    Usa hmac.compare_digest de la stdlib (implementado en C).

    Nota: si len(a) != len(b), el tiempo puede variar respecto a la longitud,
    pero no respecto al contenido. Nunca revela qué byte difiere.
    """
    return hmac.compare_digest(a, b)


def verify_mac(expected_mac: bytes, received_mac: bytes) -> bool:
    """
    Compara dos MACs de forma segura.
    Usar siempre en lugar de == cuando se comparan tokens de autenticación.
    """
    return hmac.compare_digest(expected_mac, received_mac)


def verify_token(expected_token: str, received_token: str) -> bool:
    """
    Compara dos tokens (API keys, session tokens) de forma segura.
    Ambos deben ser strings ASCII.
    """
    return hmac.compare_digest(expected_token, received_token)


# ─── Demo: diferencia entre vulnerable y seguro ───
if __name__ == "__main__":
    import time
    import statistics

    secret = b"mi_token_secreto"

    def medir(func, a, b, n=5000):
        tiempos = []
        for _ in range(n):
            t = time.perf_counter_ns()
            func(a, b)
            tiempos.append(time.perf_counter_ns() - t)
        return statistics.stdev(tiempos)

    # Comparación con primer byte incorrecto
    intento_malo  = b"\x00" + secret[1:]
    # Comparación con todos los bytes correctos excepto el último
    intento_casi  = secret[:-1] + b"\x00"

    from src.side_channel.vulnerable.aes_vulnerable import compare_vulnerable

    stdev_vulnerable_malo  = medir(compare_vulnerable, secret, intento_malo)
    stdev_vulnerable_casi  = medir(compare_vulnerable, secret, intento_casi)
    stdev_seguro_malo      = medir(compare_ct, secret, intento_malo)
    stdev_seguro_casi      = medir(compare_ct, secret, intento_casi)

    logger.info("Vulnerable — stdev intento_malo:  %.1f ns", stdev_vulnerable_malo)
    logger.info("Vulnerable — stdev intento_casi:  %.1f ns", stdev_vulnerable_casi)
    logger.info("Seguro     — stdev intento_malo:  %.1f ns", stdev_seguro_malo)
    logger.info("Seguro     — stdev intento_casi:  %.1f ns", stdev_seguro_casi)
    # En la función vulnerable, intento_casi tarda notablemente más que intento_malo.
    # En compare_ct, ambos tardan lo mismo.
```

---

## 9. Bloque 2 — Power Analysis y contramedidas adicionales

**Archivos:** `src/side_channel/attacks/power_analysis.py`, `src/side_channel/countermeasures/masking.py`, `src/side_channel/countermeasures/shuffling.py`

**Para qué sirve:** el Power Analysis (DPA) extrae claves midiendo el consumo eléctrico del hardware al procesar datos. Las contramedidas son: **masking** (operar sobre el dato XOR una máscara aleatoria) y **shuffling** (ejecutar las operaciones en orden aleatorio para romper la correlación).

```python
# src/side_channel/countermeasures/masking.py

import os
import logging

logger = logging.getLogger(__name__)


def mask(data: int, mask_value: int) -> int:
    """
    Aplica una máscara aleatoria al dato antes de procesarlo.
    El atacante ve (data XOR mask), no data directamente.
    """
    return data ^ mask_value


def unmask(masked_data: int, mask_value: int) -> int:
    """
    Revierte el enmascaramiento. XOR es su propia inversa.
    """
    return masked_data ^ mask_value


def blinded_operation(data: bytes, operation):
    """
    Aplica una operación criptográfica con blinding:
    genera una máscara aleatoria, enmascara el dato,
    aplica la operación y desenmascara el resultado.
    """
    mask_value = int.from_bytes(os.urandom(len(data)), "big")
    masked = bytes(b ^ m for b, m in zip(data, mask_value.to_bytes(len(data), "big")))
    result = operation(masked)
    return result


# src/side_channel/countermeasures/shuffling.py

import random
import logging

logger = logging.getLogger(__name__)

# S-Box estándar de AES (primera fila como ejemplo)
AES_SBOX = list(range(256))   # simplificado para el demo


def shuffled_sbox(data: list[int]) -> list[int]:
    """
    Aplica la S-Box de AES sobre cada byte de data en orden aleatorio.
    El orden aleatorio rompe la correlación entre tiempo/poder y posición del byte,
    dificultando los ataques DPA.
    """
    result = [0] * len(data)
    indices = list(range(len(data)))
    random.shuffle(indices)   # orden aleatorio de procesamiento

    for i in indices:
        result[i] = AES_SBOX[data[i]]
        logger.debug("Procesando índice %d (aleatorio)", i)

    return result
```

---

## 10. Bloque 3 — Zero-Knowledge Proofs con Groth16

**Archivo:** `src/zkp/groth16_demo.py`

**Para qué sirve:** un **zk-SNARK** con Groth16 permite demostrar que se conoce un valor $x$ tal que $f(x) = y$, sin revelar $x$. El verifier solo sabe que la afirmación es verdadera. Aplicaciones: autenticación anónima, privacidad en blockchain, verificar credenciales sin exponer datos personales.

**Flujo:**
1. **Circuito (R1CS):** se define qué se quiere probar como restricciones aritméticas.
2. **Trusted Setup:** genera parámetros públicos. Solo se hace una vez por circuito.
3. **Prove:** el prover (que conoce $x$) genera una prueba compacta.
4. **Verify:** cualquier verifier comprueba la prueba con los parámetros públicos.

**Repositorio:** [`merricx/zksnake`](https://github.com/merricx/zksnake)

```python
# src/zkp/groth16_demo.py

from zksnake.arithmetization import Var, ConstraintSystem, R1CS
from zksnake.groth16 import Groth16
import logging

logger = logging.getLogger(__name__)


# ─── 1. Definir el circuito aritmético ───
# Probar que se conoce x tal que x^3 + x + 5 == out, sin revelar x.
# (Ejemplo clásico de circuito ZK)

x    = Var('x')
out  = Var('out')
sym1 = Var('sym1')   # variable auxiliar: x^2
sym2 = Var('sym2')   # variable auxiliar: x^3

cs = ConstraintSystem()
cs.add_constraint(x * x == sym1)        # restricción 1: sym1 = x^2
cs.add_constraint(sym1 * x == sym2)     # restricción 2: sym2 = x^3
cs.add_constraint(sym2 + x + 5 == out)  # restricción 3: out = x^3 + x + 5

r1cs = R1CS(cs)
r1cs.compile()

logger.info("Circuito compilado a R1CS")


# ─── 2. Trusted Setup ───
# Genera los parámetros públicos. Solo se ejecuta una vez por circuito.
# En producción, esto lo realiza una ceremonia pública de múltiples participantes.

proof_system = Groth16(r1cs)
proof_system.setup()

logger.info("Trusted setup completado")


# ─── 3. Prover: conoce x=3 → out = 3^3 + 3 + 5 = 35 ───
# El prover resuelve el circuito con su input secreto.

solution = r1cs.solve({'x': 3})
public_witness, private_witness = r1cs.generate_witness(solution)

proof = proof_system.prove(public_witness, private_witness)

logger.info("Prueba generada")


# ─── 4. Verifier: comprueba la prueba sin ver x ───
# El verifier solo recibe la prueba y el public_witness (que contiene out=35).
# Nunca ve x=3.

is_valid = proof_system.verify(proof, public_witness)
logger.info("¿Prueba válida? %s", is_valid)


# ─── Verificación de que no se puede hacer trampa ───
import copy
fake_proof = copy.deepcopy(proof)
# Alterar la prueba
fake_proof.pi_a[0] ^= 1

is_valid_fake = proof_system.verify(fake_proof, public_witness)
logger.info("¿Prueba alterada válida? %s", is_valid_fake)   # → False
```

---

## 11. Bloque 3 — PlonK y Circom

**Archivos:** `src/zkp/plonk_demo.py`, `src/zkp/circom_integration.py`

**Para qué sirve:** PlonK es una alternativa a Groth16 que no requiere un trusted setup específico por circuito (usa un setup universal). Circom es un lenguaje para escribir circuitos ZK de forma más legible que R1CS manual.

```python
# src/zkp/plonk_demo.py
# Mismo flujo que Groth16 pero usando PlonK como sistema de prueba.
# zksnake soporta PlonK con la misma API de Groth16.

from zksnake.arithmetization import Var, ConstraintSystem, R1CS
from zksnake.plonk import PlonK   # solo cambia el sistema de prueba
import logging

logger = logging.getLogger(__name__)

x   = Var('x')
y   = Var('y')
cs  = ConstraintSystem()
cs.add_constraint(x * x == y)   # probar que se conoce la raíz cuadrada de y

r1cs = R1CS(cs)
r1cs.compile()

proof_system = PlonK(r1cs)
proof_system.setup()   # PlonK: setup universal, no específico por circuito

solution = r1cs.solve({'x': 5})   # x=5 → y=25
public_witness, private_witness = r1cs.generate_witness(solution)

proof    = proof_system.prove(public_witness, private_witness)
is_valid = proof_system.verify(proof, public_witness)
logger.info("PlonK — ¿Prueba válida? %s", is_valid)


# src/zkp/circom_integration.py
# Cargar circuitos compilados desde Circom (.r1cs + .sym)

from zksnake.arithmetization import R1CS
from zksnake.groth16 import Groth16
import logging

logger = logging.getLogger(__name__)

def load_and_prove(r1cs_path: str, sym_path: str, inputs: dict) -> bool:
    """
    Carga un circuito compilado por Circom y genera + verifica una prueba.
    r1cs_path: ruta al archivo .r1cs generado por `circom circuit.circom --r1cs`
    sym_path:  ruta al archivo .sym generado por Circom
    inputs:    dict con los valores de las señales privadas del circuito
    """
    r1cs = R1CS.from_file(r1cs_path, sym_path)
    r1cs.compile()

    proof_system = Groth16(r1cs)
    proof_system.setup()

    solution = r1cs.solve(inputs)
    public_witness, private_witness = r1cs.generate_witness(solution)
    proof = proof_system.prove(public_witness, private_witness)

    result = proof_system.verify(proof, public_witness)
    logger.info("Circuito Circom — ¿Prueba válida? %s", result)
    return result
```

---

## 12. Bloque 4 — FHE con TenSEAL (CKKS y BFV)

**Archivos:** `src/fhe/tenseal_demo/ckks_basic.py`, `src/fhe/tenseal_demo/bfv_basic.py`, `src/fhe/tenseal_demo/encrypted_linreg.py`

**Para qué sirve:** TenSEAL permite operar sobre vectores cifrados sin descifrarlos. CKKS es para números reales con pequeña pérdida de precisión (ideal para ML). BFV es para enteros exactos. El servidor nunca ve los datos: solo recibe y devuelve vectores cifrados.

**Repositorio:** [`OpenMined/TenSEAL`](https://github.com/OpenMined/TenSEAL) — Tutoriales 1 a 4 en `/tutorials/`

```python
# src/fhe/tenseal_demo/ckks_basic.py

import tenseal as ts
import logging

logger = logging.getLogger(__name__)


def setup_context() -> ts.Context:
    """
    Crea y devuelve un contexto CKKS con parámetros estándar.
    poly_modulus_degree=8192 y coeff_mod_bit_sizes=[60,40,40,60]
    permiten aproximadamente 2 multiplicaciones antes de necesitar bootstrapping.
    """
    context = ts.context(
        ts.SCHEME_TYPE.CKKS,
        poly_modulus_degree=8192,
        coeff_mod_bit_sizes=[60, 40, 40, 60],
    )
    context.generate_galois_keys()   # necesario para rotaciones y dot product
    context.global_scale = 2**40
    return context


def demo_operations() -> None:
    ctx = setup_context()

    v1 = [0, 1, 2, 3, 4]
    v2 = [4, 3, 2, 1, 0]

    # Cifrar los vectores
    enc_v1 = ts.ckks_vector(ctx, v1)
    enc_v2 = ts.ckks_vector(ctx, v2)

    # ─── Suma: cifrado + cifrado ───
    result_sum = enc_v1 + enc_v2
    logger.info("Suma cifrada: %s", result_sum.decrypt())
    # ≈ [4.0, 4.0, 4.0, 4.0, 4.0]

    # ─── Producto punto: cifrado · cifrado ───
    result_dot = enc_v1.dot(enc_v2)
    logger.info("Dot product cifrado: %s", result_dot.decrypt())
    # ≈ [10.0]

    # ─── Multiplicación por matriz (en claro): cifrado · plain_matrix ───
    matrix = [
        [73, 0.5, 8],
        [81, -5,  66],
        [0,  -1,  1],
        [2,  -2,  2],
        [1,   0,  1],
    ]
    result_mat = enc_v1.matmul(matrix)
    logger.info("Matmul cifrado: %s", result_mat.decrypt())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    demo_operations()


# ─────────────────────────────────────────────────────────────
# src/fhe/tenseal_demo/bfv_basic.py

import tenseal as ts
import logging

logger = logging.getLogger(__name__)


def setup_context_bfv() -> ts.Context:
    """
    BFV: enteros exactos. No tiene error de aproximación como CKKS.
    plain_modulus=1032193 debe ser primo y cumplir plain_modulus ≡ 1 (mod 2*poly_degree).
    """
    return ts.context(
        ts.SCHEME_TYPE.BFV,
        poly_modulus_degree=4096,
        plain_modulus=1032193,
    )


def demo_bfv() -> None:
    ctx = setup_context_bfv()

    v1 = [1, 2, 3, 4, 5]
    v2 = [5, 4, 3, 2, 1]

    enc_v1 = ts.bfv_vector(ctx, v1)
    enc_v2 = ts.bfv_vector(ctx, v2)

    # Suma exacta sobre enteros cifrados
    result_sum = enc_v1 + enc_v2
    logger.info("BFV suma exacta: %s", result_sum.decrypt())
    # → [6, 6, 6, 6, 6]  (sin error)

    # Multiplicación exacta
    result_mul = enc_v1 * enc_v2
    logger.info("BFV multiplicación exacta: %s", result_mul.decrypt())
    # → [5, 8, 9, 8, 5]


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    demo_bfv()
```

---

## 13. Bloque 4 — FHE con Concrete (TFHE compiler)

**Archivos:** `src/fhe/concrete_demo/basic_function.py`, `src/fhe/concrete_demo/sha256_fhe.py`

**Para qué sirve:** Concrete de Zama es un compilador que toma funciones Python normales y las transforma automáticamente en circuitos TFHE ejecutables sobre datos cifrados. No es necesario entender los parámetros FHE internamente: Concrete los infiere del `inputset`.

**Repositorio:** [`zama-ai/concrete`](https://github.com/zama-ai/concrete) — Docs: [`docs.zama.ai/concrete`](https://docs.zama.ai/concrete)

```python
# src/fhe/concrete_demo/basic_function.py

from concrete import fhe
import logging

logger = logging.getLogger(__name__)


# ─── Pasos explícitos: Compiler → compile → keygen → encrypt → run → decrypt ───

def add(x, y):
    # Función normal de Python. Concrete la compila a su equivalente FHE.
    return x + y

def run_explicit() -> None:
    # inputset: define el rango de valores que x e y pueden tomar.
    # Concrete usa esto para inferir los parámetros criptográficos correctos.
    inputset = [(2, 3), (0, 0), (1, 6), (7, 7), (7, 1), (3, 2), (6, 1), (1, 7), (4, 5), (5, 4)]

    compiler = fhe.Compiler(add, {"x": "encrypted", "y": "encrypted"})

    logger.info("Compilando función a circuito FHE...")
    circuit = compiler.compile(inputset)

    logger.info("Generando claves...")
    circuit.keygen()

    # Evaluar sobre varios ejemplos
    examples = [(3, 4), (1, 2), (7, 7), (0, 0)]
    for x_val, y_val in examples:
        x_enc, y_enc       = circuit.encrypt(x_val, y_val)
        result_enc          = circuit.run(x_enc, y_enc)
        result              = circuit.decrypt(result_enc)
        logger.info("%d + %d = %d (cifrado homomórficamente)", x_val, y_val, result)
        assert result == add(x_val, y_val)


# ─── Variante simplificada con decorator ───

@fhe.compiler({"x": "encrypted", "y": "encrypted"})
def mul(x, y):
    return x * y

def run_decorator() -> None:
    inputset = [(i, j) for i in range(4) for j in range(4)]
    circuit  = mul.compile(inputset)
    result   = circuit.encrypt_run_decrypt(3, 4)
    logger.info("3 * 4 (FHE) = %d", result)
    assert result == 12


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_explicit()
    run_decorator()
```

---

## 14. Tests

```bash
# Ejecutar todos los tests con detalle
pytest tests/ -v

# Con reporte de cobertura
pytest tests/ --cov=src --cov-report=term-missing

# Solo un bloque
pytest tests/test_pqc/ -v
pytest tests/test_side_channel/ -v
pytest tests/test_zkp/ -v
pytest tests/test_fhe/ -v
```

**`tests/conftest.py`** — fixtures compartidos:

```python
# tests/conftest.py

import pytest
import tenseal as ts
import oqs


@pytest.fixture
def kemalg() -> str:
    # Algoritmo KEM usado en todos los tests de PQC
    return "ML-KEM-768"


@pytest.fixture
def sigalg() -> str:
    # Algoritmo de firma usado en todos los tests de PQC
    return "ML-DSA-65"


@pytest.fixture
def sample_message() -> bytes:
    # Mensaje de prueba reutilizable en tests de firma
    return b"mensaje de prueba para tests"


@pytest.fixture
def ckks_context() -> ts.Context:
    # Contexto TenSEAL listo para usar en todos los tests FHE
    context = ts.context(
        ts.SCHEME_TYPE.CKKS,
        poly_modulus_degree=8192,
        coeff_mod_bit_sizes=[60, 40, 40, 60],
    )
    context.generate_galois_keys()
    context.global_scale = 2**40
    return context
```

**Convenciones de tests:**
- Tests de FHE usan `abs(resultado - esperado) < 1e-3` para tolerancia CKKS.
- Tests de BFV usan `==` exacto (sin tolerancia).
- Tests de timing usan mínimo 5000 muestras para significancia estadística.

---

## 15. Referencias

### Estándares NIST (lectura obligatoria)

| Documento | Qué leer | URL |
|-----------|----------|-----|
| FIPS 203 (ML-KEM) | §2 Notación, §4 Parámetros, §7.1–7.3 | [PDF](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf) |
| FIPS 204 (ML-DSA) | §2, §5 Parámetros, §5.2–5.4 | [PDF](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf) |
| FIPS 205 (SLH-DSA) | §1–3 | [Web](https://csrc.nist.gov/pubs/fips/205/final) |

### Papers matemáticos (orden de lectura)

| Título | URL |
|--------|-----|
| Tutorial LWE, Ring-LWE y FHE (con código Python) | [arXiv:2208.08125](https://arxiv.org/pdf/2208.08125) |
| FHE Textbook: TFHE, BFV, CKKS, BGV | [arXiv:2503.05136](https://arxiv.org/pdf/2503.05136) |
| SageMath para retículos (práctico) | [CyBOK PDF](https://www.cybok.org/media/downloads/Exploring_Lattices_and_Algebraic_Structures_in_SageMath.pdf) |
| zk-SNARKs: de teoría a práctica | [arXiv:2502.02387](https://arxiv.org/pdf/2502.02387) |

### Repositorios de referencia

| Repositorio | Qué cubre |
|-------------|-----------|
| [open-quantum-safe/liboqs-python](https://github.com/open-quantum-safe/liboqs-python) | ML-KEM, ML-DSA, SLH-DSA — ejemplos oficiales en `/examples/` |
| [OpenMined/TenSEAL](https://github.com/OpenMined/TenSEAL) | CKKS, BFV sobre tensores — tutoriales en `/tutorials/` |
| [zama-ai/concrete](https://github.com/zama-ai/concrete) | TFHE compiler para Python |
| [zama-ai/concrete-ml](https://github.com/zama-ai/concrete-ml) | ML con FHE (API estilo sklearn) |
| [merricx/zksnake](https://github.com/merricx/zksnake) | Groth16, PlonK en Python — educacional |
| [deviant101/side-channel-attacks-countermeasures](https://github.com/deviant101/side-channel-attacks-countermeasures) | Timing attack + DPA + contramedidas en Python |
| [aws-samples/sample-post-quantum-tls-python](https://github.com/aws-samples/sample-post-quantum-tls-python) | Hybrid TLS 1.3 con ML-KEM en Python real |
| [kacimo22/QSIP](https://github.com/kacimo22/QSIP) | SIP + TLS 1.3 híbrido completo (Kyber + ML-DSA) |

### Guías de constant-time

- [Intel — Mitigate Timing Side-Channel Crypto](https://www.intel.com/content/www/us/en/develop/articles/software-security-guidance/secure-coding/mitigate-timing-side-channel-crypto-implementation.html)
- [Red Hat — The need for constant-time cryptography](https://research.redhat.com/blog/article/the-need-for-constant-time-cryptography/)
- [Python `hmac.compare_digest`](https://docs.python.org/3/library/hmac.html#hmac.compare_digest)

---

> **Aviso:** `liboqs-python` y `zksnake` son para prototipado y evaluación, no para producción sin auditoría formal. Python puro no garantiza tiempo constante en aritmética entera; las librerías usadas aquí delegan las operaciones críticas a C/Rust.
