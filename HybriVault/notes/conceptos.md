Proyecto 3 — Criptografía Post-Cuántica, Side-Channels y Nuevos Paradigmas
Implementación práctica de los fundamentos de criptografía post-cuántica (ML-KEM, ML-DSA), ataques de canal lateral con sus contramedidas, y una introducción a los paradigmas emergentes de Zero-Knowledge Proofs y Fully Homomorphic Encryption.

Índice
Requisitos previos
Instalación
Estructura del proyecto
Bloque 1 — Criptografía Post-Cuántica
Bloque 2 — Side-Channel Attacks
Bloque 3 — Zero-Knowledge Proofs
Bloque 4 — Fully Homomorphic Encryption
Tests
Benchmarks
Referencias y Documentación
1. Requisitos previos
Python 3.10+
CMake ≥ 3.15 (requerido por liboqs para compilar la librería C)
Compilador C compatible (gcc / clang)
Rust ≥ 1.77 (requerido por zksnake, que usa extensiones Rust vía maturin)
2. Instalación
# Clonar el repositorio
git clone https://github.com/<usuario>/proyecto3.git
cd proyecto3

# Crear entorno virtual
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# Instalar dependencias
pip install -U pip wheel setuptools
pip install -r requirements.txt
requirements.txt

liboqs-python>=0.11.0
tenseal>=0.3.14
concrete-python>=2.5.0
zksnake>=0.1.0
cryptography>=42.0.0
numpy>=1.26.0
matplotlib>=3.8.0
scipy>=1.12.0
pytest>=8.0.0
pytest-cov>=5.0.0
jupyterlab>=4.0.0
Nota sobre liboqs: si la descarga automática de la librería C falla, compilar manualmente:

git clone --depth=1 https://github.com/open-quantum-safe/liboqs
cmake -S liboqs -B liboqs/build -DBUILD_SHARED_LIBS=ON
cmake --build liboqs/build --parallel 4
cmake --install liboqs/build
3. Estructura del proyecto
proyecto3/
├── src/
│   ├── pqc/            # ML-KEM, ML-DSA, Hybrid KEM
│   ├── side_channel/   # Timing attack demo + contramedidas
│   ├── zkp/            # Groth16, PlonK con zksnake
│   └── fhe/            # TenSEAL (CKKS/BFV) + Concrete (TFHE)
├── tests/
│   ├── test_pqc/
│   ├── test_side_channel/
│   ├── test_zkp/
│   └── test_fhe/
├── notebooks/
├── docs/
│   ├── teoria/
│   └── referencias/
└── scripts/
4. Bloque 1 — Criptografía Post-Cuántica
Contexto
El Algoritmo de Shor factoriza enteros en tiempo polinomial en una computadora cuántica, lo que rompe RSA, ECC, DSA y ECDH. El Algoritmo de Grover reduce la seguridad de claves simétricas a la mitad (AES-128 → 64 bits de seguridad efectiva; por eso se adopta AES-256).

Los algoritmos estandarizados por NIST en agosto de 2024 (FIPS 203, 204, 205) se basan en problemas matemáticamente duros para computadoras cuánticas:

LWE (Learning With Errors): dado $(A, b = As + e)$, encontrar $s$ es computacionalmente inviable.
Ring-LWE: versión eficiente sobre el anillo $R_q = \mathbb{Z}_q[x]/(x^n + 1)$.
Module-LWE: combinación de ambos; base de ML-KEM y ML-DSA.
Estándares NIST
Estándar	Algoritmo	Propósito	Parameter Sets
FIPS 203	ML-KEM (Kyber)	Key Encapsulation	512 / 768 / 1024
FIPS 204	ML-DSA (Dilithium)	Firma digital	44 / 65 / 87
FIPS 205	SLH-DSA (SPHINCS+)	Firma digital hash-based	múltiples
Uso — ML-KEM (Key Encapsulation)
Fuente oficial del ejemplo: liboqs-python/examples/kem.py

import logging
from pprint import pformat
from sys import stdout
import oqs

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler(stdout))

logger.info("liboqs version: %s", oqs.oqs_version())
logger.info(
    "Enabled KEM mechanisms:\n%s",
    pformat(oqs.get_enabled_kem_mechanisms(), compact=True),
)

kemalg = "ML-KEM-768"   # NIST Category 3 — recomendado por defecto

with oqs.KeyEncapsulation(kemalg) as client:
    with oqs.KeyEncapsulation(kemalg) as server:
        # 1. KeyGen: client genera su par de claves
        public_key_client = client.generate_keypair()

        # 2. Encaps: server encapsula un secreto con la clave pública del client
        ciphertext, shared_secret_server = server.encap_secret(public_key_client)

        # 3. Decaps: client recupera el mismo secreto compartido
        shared_secret_client = client.decap_secret(ciphertext)

        logger.info(
            "Shared secrets coincide: %s",
            shared_secret_client == shared_secret_server,
        )
Uso — ML-DSA (Firma Digital)
Fuente oficial del ejemplo: liboqs-python/examples/sig.py

import logging
from pprint import pformat
from sys import stdout
import oqs

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler(stdout))

message = b"Mensaje a firmar y verificar"
sigalg = "ML-DSA-65"   # NIST Category 3

with oqs.Signature(sigalg) as signer, oqs.Signature(sigalg) as verifier:
    logger.info("Signature details:\n%s", pformat(signer.details))

    # 1. KeyGen
    signer_public_key = signer.generate_keypair()

    # 2. Sign
    signature = signer.sign(message)

    # 3. Verify
    is_valid = verifier.verify(message, signature, signer_public_key)
    logger.info("Valid signature? %s", is_valid)
Hybrid KEM — X25519 + ML-KEM-768
Patrón recomendado para transición: el secreto final es seguro si al menos uno de los dos esquemas lo es.

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
import oqs

# Lado clásico
x25519_priv = X25519PrivateKey.generate()
x25519_pub = x25519_priv.public_key()
ss_classical = x25519_priv.exchange(x25519_pub)

# Lado post-cuántico
with oqs.KeyEncapsulation("ML-KEM-768") as kem:
    pk_pq = kem.generate_keypair()
    ct_pq, ss_pq = kem.encap_secret(pk_pq)

# Combinación mediante HKDF
combined_key = HKDF(
    algorithm=hashes.SHA256(),
    length=32,
    salt=None,
    info=b"hybrid-kem-v1",
).derive(ss_classical + ss_pq)
5. Bloque 2 — Side-Channel Attacks
Concepto
Un timing attack explota que la comparación simple (==) en Python termina en el primer byte diferente, revelando cuántos bytes del secreto coinciden con la entrada del atacante según el tiempo de respuesta.

# VULNERABLE: early-exit revela información sobre el secreto
def compare_vulnerable(secret: bytes, attempt: bytes) -> bool:
    if len(secret) != len(attempt):
        return False
    for a, b in zip(secret, attempt):
        if a != b:
            return False   # ← termina aquí; el atacante mide el tiempo
    return True
Mitigación — Constant-Time con hmac.compare_digest
La stdlib de Python provee hmac.compare_digest para comparación en tiempo constante respecto al contenido (no revela bytes por timing). Es la mitigación mínima exigida en cualquier código que compare tokens, MACs o hashes de contraseñas.

import hmac

# CORRECTO: tiempo de ejecución no depende del contenido
def compare_constant_time(secret: bytes, attempt: bytes) -> bool:
    return hmac.compare_digest(secret, attempt)
Limitación conocida: Python puro no puede garantizar tiempo constante en aritmética entera. Para operaciones criptográficas de bajo nivel (aritmética de curvas elípticas, exponenciación modular), usar la librería cryptography que delega a OpenSSL en C.

Contramedidas implementadas
Técnica	Protege contra	Archivo
hmac.compare_digest	Timing attack en comparación	countermeasures/constant_time.py
Data masking	Power Analysis (DPA)	countermeasures/masking.py
Operation blinding	Simple Power Analysis (SPA)	countermeasures/masking.py
Operation shuffling	Correlación power trace ↔ dato	countermeasures/shuffling.py
Proyecto de referencia
github.com/deviant101/side-channel-attacks-countermeasures

src/
├── aes_implementation.py   # AES con timing-dependent branches
├── timing_attack.py        # Mide correlación tiempo ↔ bytes correctos
├── power_analysis.py       # Simulación DPA
└── countermeasures.py      # Constant-time + masking + shuffling
6. Bloque 3 — Zero-Knowledge Proofs
Concepto
Un zk-SNARK (Zero-Knowledge Succinct Non-interactive Argument of Knowledge) permite a un prover demostrar que conoce un valor $x$ tal que $f(x) = y$, sin revelar $x$, en un solo mensaje no-interactivo verificable por cualquier tercero.

Componentes:

R1CS (Rank-1 Constraint System): representación del circuito aritmético.
QAP (Quadratic Arithmetic Program): transformación del R1CS a polinomios.
Trusted Setup: generación de parámetros públicos (una sola vez por circuito).
Groth16: esquema de prueba sobre curvas BN254/BLS12-381.
Librería — zksnake
pip install zksnake
from zksnake.arithmetization import Var, ConstraintSystem, R1CS
from zksnake.groth16 import Groth16

# 1. Definir el circuito: probar que se conoce x tal que x^3 + x + 5 == out
x   = Var('x')
out = Var('out')
sym1 = Var('sym1')
sym2 = Var('sym2')

cs = ConstraintSystem()
cs.add_constraint(x * x == sym1)        # sym1 = x^2
cs.add_constraint(sym1 * x == sym2)     # sym2 = x^3
cs.add_constraint(sym2 + x + 5 == out)  # out  = x^3 + x + 5

r1cs = R1CS(cs)
r1cs.compile()

# 2. Trusted setup (una sola vez por circuito)
proof_system = Groth16(r1cs)
proof_system.setup()

# 3. Prover: conoce x=3 → out=35
solution = r1cs.solve({'x': 3})
public_witness, private_witness = r1cs.generate_witness(solution)
proof = proof_system.prove(public_witness, private_witness)

# 4. Verifier: comprueba la prueba sin ver x
assert proof_system.verify(proof, public_witness)

# Alternativa: importar circuito desde Circom
# r1cs = R1CS.from_file("circuit.r1cs", "circuit.sym")
zksnake es de uso educacional y prototipado. Para producción: gnark (Go), arkworks (Rust), halo2 (Rust/Zcash).

7. Bloque 4 — Fully Homomorphic Encryption
Concepto
FHE (Fully Homomorphic Encryption) permite calcular $f(x)$ directamente sobre el cifrado $E(x)$, obteniendo $E(f(x))$, sin nunca descifrar los datos. El servidor procesa datos sensibles sin verlos.

Esquemas principales:

Esquema	Tipo de dato	Librería Python
BFV	Enteros (exacto)	TenSEAL
CKKS	Reales aproximados	TenSEAL
TFHE	Booleano / enteros pequeños	Concrete (Zama)
TenSEAL — CKKS y BFV
Fuente: github.com/OpenMined/TenSEAL

pip install tenseal
import tenseal as ts

# ─── CKKS: números reales aproximados ───
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[60, 40, 40, 60],
)
context.generate_galois_keys()
context.global_scale = 2**40

v1 = [0, 1, 2, 3, 4]
v2 = [4, 3, 2, 1, 0]

enc_v1 = ts.ckks_vector(context, v1)
enc_v2 = ts.ckks_vector(context, v2)

print(( enc_v1 + enc_v2).decrypt())    # ≈ [4, 4, 4, 4, 4]
print(enc_v1.dot(enc_v2).decrypt())    # ≈ [10]

# ─── BFV: enteros exactos ───
ctx_bfv = ts.context(
    ts.SCHEME_TYPE.BFV,
    poly_modulus_degree=4096,
    plain_modulus=1032193,
)
enc_i = ts.bfv_vector(ctx_bfv, [1, 2, 3])
enc_j = ts.bfv_vector(ctx_bfv, [4, 5, 6])
print((enc_i + enc_j).decrypt())   # [5, 7, 9]  (exacto)
Tutoriales oficiales disponibles en /tutorials/:

Tutorial 1: Logistic Regression sobre datos cifrados
Tutorial 2: Números aproximados con CKKS
Tutorial 3: Benchmarks
Tutorial 4: Convolución cifrada sobre MNIST
Concrete — TFHE Compiler (Zama)
Fuente: github.com/zama-ai/concrete
Docs: docs.zama.ai/concrete

pip install concrete-python
from concrete import fhe

# Pasos explícitos: compile → keygen → encrypt → run → decrypt
def add(x, y):
    return x + y

compiler = fhe.Compiler(add, {"x": "encrypted", "y": "encrypted"})
inputset = [(2, 3), (0, 0), (1, 6), (7, 7), (3, 2), (6, 1), (1, 7), (4, 5)]

circuit = compiler.compile(inputset)
circuit.keygen()

x_enc, y_enc = circuit.encrypt(2, 6)
result_enc   = circuit.run(x_enc, y_enc)
result       = circuit.decrypt(result_enc)
assert result == add(2, 6)   # → 8

# Variante con decorator (uso simplificado)
@fhe.compiler({"x": "encrypted", "y": "encrypted"})
def mul(x, y):
    return x * y

circuit2 = mul.compile(inputset)
assert circuit2.encrypt_run_decrypt(3, 4) == 12
8. Tests
# Ejecutar todos los tests
pytest tests/ -v

# Con reporte de cobertura
pytest tests/ --cov=src --cov-report=term-missing

# Solo un bloque
pytest tests/test_pqc/ -v
pytest tests/test_side_channel/ -v
pytest tests/test_zkp/ -v
pytest tests/test_fhe/ -v
Convenciones:

Fixtures globales en tests/conftest.py
Tests de timing usan time.perf_counter_ns() con mínimo 1000 muestras
Tests de FHE verifican que abs(resultado_descifrado - valor_esperado) < tolerancia
9. Benchmarks
# Benchmarks de rendimiento PQC
python scripts/benchmark_pqc.py

# Benchmarks FHE
python scripts/benchmark_fhe.py

# Medición de timing leaks
python scripts/timing_measurement.py
Métricas aproximadas de ML-DSA-44 (referencia hardware moderno):

Operación	ML-DSA-44	ECDSA P-256
KeyGen	~0.05 ms	~0.04 ms
Sign	~0.12 ms	~0.06 ms
Verify	~0.03 ms	~0.08 ms
10. Referencias y Documentación
Estándares NIST (lectura obligatoria)
Documento	URL
FIPS 203 — ML-KEM	https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf
FIPS 204 — ML-DSA	https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf
FIPS 205 — SLH-DSA	https://csrc.nist.gov/pubs/fips/205/final
Papers
Título	URL
Tutorial LWE, Ring-LWE y FHE	https://arxiv.org/pdf/2208.08125
FHE Textbook (TFHE/BFV/CKKS/BGV con código)	https://arxiv.org/pdf/2503.05136
SageMath para retículos	https://www.cybok.org/media/downloads/Exploring_Lattices_and_Algebraic_Structures_in_SageMath.pdf
zk-SNARKs: teoría a práctica	https://arxiv.org/pdf/2502.02387
Proyectos de referencia
Proyecto	Repositorio	Qué cubre
liboqs-python	https://github.com/open-quantum-safe/liboqs-python	ML-KEM, ML-DSA, SLH-DSA en Python
TenSEAL	https://github.com/OpenMined/TenSEAL	CKKS, BFV sobre tensores
Concrete (Zama)	https://github.com/zama-ai/concrete	TFHE compiler Python→FHE
Concrete-ML (Zama)	https://github.com/zama-ai/concrete-ml	ML con FHE (sklearn API)
zksnake	https://github.com/merricx/zksnake	Groth16 y PlonK en Python
side-channel-attacks	https://github.com/deviant101/side-channel-attacks-countermeasures	Timing + DPA + contramedidas
AWS PQ TLS Python	https://github.com/aws-samples/sample-post-quantum-tls-python	Hybrid TLS 1.3 con ML-KEM
QSIP (SIP + PQC)	https://github.com/kacimo22/QSIP	TLS 1.3 híbrido completo
Guías de constant-time
Intel: https://www.intel.com/content/www/us/en/develop/articles/software-security-guidance/secure-coding/mitigate-timing-side-channel-crypto-implementation.html
Red Hat: https://research.redhat.com/blog/article/the-need-for-constant-time-cryptography/
Python hmac.compare_digest: https://docs.python.org/3/library/hmac.html#hmac.compare_digest
Advertencias de seguridad
liboqs-python está diseñado para prototipado y evaluación. No para producción sin revisión formal.
Python puro no garantiza tiempo constante en aritmética entera. El código crítico de producción debe estar en C/Rust.
zksnake es educacional; no ha pasado auditoría de seguridad formal.
Los parámetros FHE (poly_modulus_degree, coeff_mod_bit_sizes) deben ajustarse por profundidad multiplicativa del circuito.
Documentación generada para el Proyecto 3 — Fundamentos Post-Cuánticos, Side-Channels y Nuevos Paradigmas.
