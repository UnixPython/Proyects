================================================================================
  PROYECTO 3 — Post-Cuántica, Side-Channels y Nuevos Paradigmas
  Estructura comentada: qué hace cada archivo
================================================================================

proyecto3/
│
├── README.md
│   # Documentación principal. Explica el proyecto completo, cómo
│   # instalarlo, qué hace cada bloque y cómo ejecutar los tests.
│
├── requirements.txt
│   # Lista de librerías que el proyecto necesita.
│   # Se instalan con: pip install -r requirements.txt
│
├── .gitignore
│   # Archivos que Git debe ignorar: .venv/, __pycache__/, *.pyc, .env
│
│
│
├── src/
│   # Código fuente principal. Todo lo que el proyecto implementa vive aquí.
│   # Dividido en 4 carpetas, una por bloque temático.
│   │
│   │
│   ├── pqc/
│   │   # Bloque 1: Criptografía Post-Cuántica (ML-KEM y ML-DSA)
│   │   # Usa la librería liboqs-python (Open Quantum Safe).
│   │   │
│   │   ├── __init__.py
│   │   │   # Archivo vacío. Le dice a Python que esta carpeta es un módulo.
│   │   │
│   │   ├── kem/
│   │   │   # KEM = Key Encapsulation Mechanism.
│   │   │   # Es el reemplazo post-cuántico de Diffie-Hellman / RSA para
│   │   │   # intercambio de claves.
│   │   │   │
│   │   │   ├── __init__.py
│   │   │   │   # Vacío. Declara la carpeta como módulo.
│   │   │   │
│   │   │   ├── ml_kem.py
│   │   │   │   # Contiene la clase MlKem.
│   │   │   │   # Responsabilidad: envolver el uso de ML-KEM-512/768/1024
│   │   │   │   # de liboqs para hacer más legible el flujo
│   │   │   │   # KeyGen → Encaps → Decaps.
│   │   │   │   # Lo que hace:
│   │   │   │   #   - generate_keypair(): genera clave pública + secreta
│   │   │   │   #   - encapsulate(public_key): devuelve (ciphertext, shared_secret)
│   │   │   │   #   - decapsulate(ciphertext): recupera el shared_secret
│   │   │   │
│   │   │   └── hybrid_kem.py
│   │   │       # Contiene la clase HybridKem.
│   │   │       # Responsabilidad: combinar X25519 (clásico) con ML-KEM-768
│   │   │       # (post-cuántico) para un KEM híbrido seguro en transición.
│   │   │       # El secreto final es: HKDF(ss_x25519 || ss_mlkem).
│   │   │       # Lo que hace:
│   │   │       #   - exchange(): ejecuta ambos KEMs y combina los secretos
│   │   │       #     con HKDF-SHA256 en una sola clave simétrica de 32 bytes.
│   │   │
│   │   ├── signatures/
│   │   │   # Firmas digitales post-cuánticas.
│   │   │   # Reemplazo de ECDSA / RSA-PSS para autenticar mensajes.
│   │   │   │
│   │   │   ├── __init__.py
│   │   │   │   # Vacío. Declara la carpeta como módulo.
│   │   │   │
│   │   │   ├── ml_dsa.py
│   │   │   │   # Contiene la clase MlDsa.
│   │   │   │   # Responsabilidad: envolver ML-DSA-44/65/87 de liboqs
│   │   │   │   # para hacer legible el flujo KeyGen → Sign → Verify.
│   │   │   │   # Lo que hace:
│   │   │   │   #   - generate_keypair(): genera clave pública + secreta
│   │   │   │   #   - sign(message): firma un mensaje en bytes
│   │   │   │   #   - verify(message, signature, public_key): True/False
│   │   │   │
│   │   │   └── slh_dsa.py
│   │   │       # Contiene la clase SlhDsa.
│   │   │       # Responsabilidad: igual que ml_dsa.py pero para SLH-DSA
│   │   │       # (SPHINCS+), que es una firma basada solo en funciones hash.
│   │   │       # Más conservadora en seguridad, pero firmas más grandes.
│   │   │
│   │   └── utils/
│   │       │
│   │       ├── __init__.py
│   │       │   # Vacío. Declara la carpeta como módulo.
│   │       │
│   │       └── key_serialization.py
│   │           # Funciones de utilidad para guardar y cargar claves.
│   │           # Responsabilidad: serializar claves PQC a disco (bytes/base64)
│   │           # y deserializarlas para reutilizarlas entre sesiones.
│   │           # Lo que hace:
│   │           #   - save_key(key: bytes, path: str): escribe la clave en disco
│   │           #   - load_key(path: str) -> bytes: lee la clave desde disco
│   │           #   - to_base64(key: bytes) -> str: convierte a base64 legible
│   │           #   - from_base64(encoded: str) -> bytes: invierte la conversión
│   │
│   │
│   ├── side_channel/
│   │   # Bloque 2: Side-Channel Attacks y contramedidas.
│   │   # Demuestra cómo un timing attack funciona y cómo prevenirlo.
│   │   │
│   │   ├── __init__.py
│   │   │   # Vacío. Declara la carpeta como módulo.
│   │   │
│   │   ├── attacks/
│   │   │   # Implementaciones de los ataques (solo para demo/educación).
│   │   │   │
│   │   │   ├── __init__.py
│   │   │   │   # Vacío. Declara la carpeta como módulo.
│   │   │   │
│   │   │   ├── timing_attack.py
│   │   │   │   # Contiene la función measure_timing() y run_attack().
│   │   │   │   # Responsabilidad: demostrar que comparar con == revela
│   │   │   │   # cuántos bytes del secreto son correctos midiendo el tiempo.
│   │   │   │   # Lo que hace:
│   │   │   │   #   - measure_timing(secret, attempt): mide nanosegundos
│   │   │   │   #     que tarda la comparación vulnerable vs la segura
│   │   │   │   #   - run_attack(secret): intenta reconstruir el secreto
│   │   │   │   #     byte a byte usando correlación de tiempos
│   │   │   │   #   - plot_results(): genera gráfica de correlación
│   │   │   │
│   │   │   └── power_analysis.py
│   │   │       # Contiene la clase PowerAnalysisSimulator.
│   │   │       # Responsabilidad: simular un ataque DPA (Differential Power
│   │   │       # Analysis) sobre AES vulnerable.
│   │   │       # Lo que hace:
│   │   │       #   - simulate_power_trace(key_byte, plaintext): simula
│   │   │       #     trazas de consumo eléctrico dependientes del dato
│   │   │       #   - correlate_traces(): encuentra el byte de clave con
│   │   │       #     mayor correlación a la traza de poder
│   │   │
│   │   ├── vulnerable/
│   │   │   # Implementaciones intencionalmente inseguras para los demos.
│   │   │   │
│   │   │   ├── __init__.py
│   │   │   │   # Vacío. Declara la carpeta como módulo.
│   │   │   │
│   │   │   └── aes_vulnerable.py
│   │   │       # Implementación de AES sin ninguna protección de timing.
│   │   │       # Responsabilidad: ser el objetivo de los ataques de los demos.
│   │   │       # Lo que hace:
│   │   │       #   - compare_vulnerable(a, b): compara con == (early-exit)
│   │   │       #   - encrypt_vulnerable(key, data): AES con branches
│   │   │       #     dependientes de los datos (timing variable)
│   │   │       # NOTA: No usar este código en producción. Solo es para demo.
│   │   │
│   │   └── countermeasures/
│   │       # Contramedidas reales aplicables en producción.
│   │       │
│   │       ├── __init__.py
│   │       │   # Vacío. Declara la carpeta como módulo.
│   │       │
│   │       ├── constant_time.py
│   │       │   # Contiene funciones de comparación en tiempo constante.
│   │       │   # Responsabilidad: garantizar que el tiempo de comparación
│   │       │   # NO revele información sobre el secreto.
│   │       │   # Lo que hace:
│   │       │   #   - compare_ct(a, b): wrapper de hmac.compare_digest
│   │       │   #   - verify_mac(expected, received): compara MACs de forma segura
│   │       │   #   - verify_token(expected, received): compara tokens/API keys
│   │       │
│   │       ├── masking.py
│   │       │   # Técnica de enmascaramiento de datos.
│   │       │   # Responsabilidad: ocultar el valor real del dato al procesarlo
│   │       │   # sumando un valor aleatorio (máscara) antes de operar.
│   │       │   # Lo que hace:
│   │       │   #   - mask(data, mask_value): aplica XOR con valor aleatorio
│   │       │   #   - unmask(masked_data, mask_value): revierte el enmascaramiento
│   │       │   #   - blinded_operation(data, func): aplica func con blinding
│   │       │
│   │       └── shuffling.py
│   │           # Técnica de reordenamiento aleatorio de operaciones.
│   │           # Responsabilidad: romper la correlación entre el orden de
│   │           # ejecución y el consumo de poder medible por un atacante.
│   │           # Lo que hace:
│   │           #   - shuffled_sbox(data): aplica S-Box de AES en orden
│   │           #     aleatorio para dificultar el ataque DPA
│   │
│   │
│   ├── zkp/
│   │   # Bloque 3: Zero-Knowledge Proofs (pruebas de conocimiento cero).
│   │   # Usa zksnake (Python). Solo para educación y prototipado.
│   │   │
│   │   ├── __init__.py
│   │   │   # Vacío. Declara la carpeta como módulo.
│   │   │
│   │   ├── groth16_demo.py
│   │   │   # Demo completo del flujo Groth16.
│   │   │   # Responsabilidad: mostrar cómo construir un circuito aritmético
│   │   │   # (R1CS), hacer el trusted setup, generar una prueba y verificarla.
│   │   │   # Lo que hace:
│   │   │   #   - build_circuit(): define las restricciones del circuito
│   │   │   #   - setup(): genera los parámetros públicos (una sola vez)
│   │   │   #   - prove(secret_input): genera prueba sin revelar el input
│   │   │   #   - verify(proof, public_output): devuelve True si la prueba es válida
│   │   │
│   │   ├── plonk_demo.py
│   │   │   # Demo del esquema PlonK (alternativa a Groth16 sin trusted setup).
│   │   │   # Responsabilidad: mismo flujo que groth16_demo.py pero con PlonK,
│   │   │   # que no requiere un trusted setup específico por circuito.
│   │   │   # Lo que hace: mismo flujo que Groth16 pero usando PlonK como
│   │   │   # sistema de prueba.
│   │   │
│   │   └── circom_integration.py
│   │       # Importar circuitos compilados desde Circom.
│   │       # Responsabilidad: cargar archivos .r1cs y .sym generados por
│   │       # el compilador Circom y usarlos directamente con zksnake.
│   │       # Lo que hace:
│   │       #   - load_circuit(r1cs_path, sym_path): carga el circuito Circom
│   │       #   - prove_from_circom(circuit, inputs): genera la prueba
│   │
│   │
│   └── fhe/
│       # Bloque 4: Fully Homomorphic Encryption.
│       # Dos herramientas distintas: TenSEAL (CKKS/BFV) y Concrete (TFHE).
│       │
│       ├── __init__.py
│       │   # Vacío. Declara la carpeta como módulo.
│       │
│       ├── tenseal_demo/
│       │   # Demos con TenSEAL (OpenMined). Opera sobre vectores cifrados.
│       │   │
│       │   ├── __init__.py
│       │   │   # Vacío. Declara la carpeta como módulo.
│       │   │
│       │   ├── ckks_basic.py
│       │   │   # Demo de operaciones básicas con el esquema CKKS.
│       │   │   # CKKS trabaja con números reales aproximados.
│       │   │   # Responsabilidad: mostrar cómo cifrar vectores de floats y
│       │   │   # operar sobre ellos sin descifrarlos.
│       │   │   # Lo que hace:
│       │   │   #   - setup_context(): crea el contexto CKKS con parámetros
│       │   │   #   - encrypt_vector(ctx, v): cifra un vector de floats
│       │   │   #   - add_encrypted(enc_v1, enc_v2): suma dos vectores cifrados
│       │   │   #   - dot_encrypted(enc_v1, enc_v2): producto punto cifrado
│       │   │   #   - matmul_encrypted(enc_v, matrix): multiplicación matricial
│       │   │
│       │   ├── bfv_basic.py
│       │   │   # Demo de operaciones básicas con el esquema BFV.
│       │   │   # BFV trabaja con enteros exactos (sin aproximación).
│       │   │   # Responsabilidad: mostrar cómo cifrar vectores de enteros
│       │   │   # y hacer aritmética exacta sobre ellos cifrados.
│       │   │   # Lo que hace:
│       │   │   #   - setup_context(): crea el contexto BFV con parámetros
│       │   │   #   - encrypt_ints(ctx, v): cifra un vector de enteros
│       │   │   #   - add_encrypted(enc_v1, enc_v2): suma exacta sobre cifrado
│       │   │   #   - mul_encrypted(enc_v1, enc_v2): multiplicación exacta
│       │   │
│       │   └── encrypted_linreg.py
│       │       # Regresión lineal sobre datos cifrados con CKKS.
│       │       # Responsabilidad: demostrar un caso de uso real donde el
│       │       # servidor aplica un modelo de ML sobre datos que nunca ve.
│       │       # Lo que hace:
│       │       #   - train_model(X, y): entrena en claro (lado cliente)
│       │       #   - predict_encrypted(enc_X, weights): inferencia sobre cifrado
│       │       #   - decrypt_result(enc_pred): el cliente descifra el resultado
│       │
│       └── concrete_demo/
│           # Demos con Concrete de Zama. Compilador TFHE para Python.
│           │
│           ├── __init__.py
│           │   # Vacío. Declara la carpeta como módulo.
│           │
│           ├── basic_function.py
│           │   # Demo mínimo de Concrete: compilar una función Python a FHE.
│           │   # Responsabilidad: mostrar el flujo completo de Concrete:
│           │   # define función → compile → keygen → encrypt → run → decrypt.
│           │   # Lo que hace:
│           │   #   - compile_add(): compila add(x, y) = x + y al circuito FHE
│           │   #   - run_encrypted(circuit, x, y): ejecuta la suma sobre cifrado
│           │   #   - verify_result(result, expected): comprueba que el resultado
│           │   #     descifrado es correcto
│           │
│           └── sha256_fhe.py
│               # Implementación de SHA-256 compilada a FHE con Concrete.
│               # Responsabilidad: mostrar un caso avanzado donde se ejecuta
│               # una función criptográfica completa sobre datos cifrados.
│               # Es el demo avanzado oficial de Zama.
│               # Lo que hace:
│               #   - compile_sha256(): compila SHA-256 al circuito FHE
│               #   - hash_encrypted(circuit, enc_data): aplica SHA-256 cifrado
│
│
│
├── tests/
│   # Tests unitarios y de integración para cada bloque.
│   # Se ejecutan con: pytest tests/ -v
│   │
│   ├── __init__.py
│   │   # Vacío. Declara la carpeta como módulo de tests.
│   │
│   ├── conftest.py
│   │   # Fixtures compartidos entre todos los tests.
│   │   # Responsabilidad: configurar datos reutilizables una sola vez.
│   │   # Lo que contiene:
│   │   #   - fixture kemalg: devuelve "ML-KEM-768" para tests de KEM
│   │   #   - fixture sigalg: devuelve "ML-DSA-65" para tests de firma
│   │   #   - fixture sample_message: bytes de mensaje de prueba
│   │   #   - fixture ckks_context: contexto TenSEAL listo para usar
│   │
│   ├── test_pqc/
│   │   │
│   │   ├── __init__.py
│   │   │   # Vacío.
│   │   │
│   │   ├── test_ml_kem.py
│   │   │   # Tests del archivo src/pqc/kem/ml_kem.py
│   │   │   # Verifica:
│   │   │   #   - que KeyGen genera claves de longitud correcta
│   │   │   #   - que Encaps + Decaps producen el mismo shared_secret
│   │   │   #   - que un ciphertext modificado falla en Decaps
│   │   │   #   - que ML-KEM-512, ML-KEM-768 y ML-KEM-1024 funcionan
│   │   │
│   │   ├── test_ml_dsa.py
│   │   │   # Tests del archivo src/pqc/signatures/ml_dsa.py
│   │   │   # Verifica:
│   │   │   #   - que Sign produce una firma de longitud correcta
│   │   │   #   - que Verify devuelve True con firma válida
│   │   │   #   - que Verify devuelve False con mensaje alterado
│   │   │   #   - que Verify devuelve False con firma alterada
│   │   │
│   │   ├── test_hybrid_kem.py
│   │   │   # Tests del archivo src/pqc/kem/hybrid_kem.py
│   │   │   # Verifica:
│   │   │   #   - que el secreto híbrido tiene exactamente 32 bytes
│   │   │   #   - que dos lados del intercambio obtienen el mismo secreto
│   │   │   #   - que el secreto cambia con cada llamada (efímero)
│   │   │
│   │   └── test_key_serialization.py
│   │       # Tests del archivo src/pqc/utils/key_serialization.py
│   │       # Verifica:
│   │       #   - que save_key/load_key son inversas entre sí
│   │       #   - que to_base64/from_base64 son inversas entre sí
│   │       #   - que cargar una clave guardada produce el mismo resultado
│   │
│   ├── test_side_channel/
│   │   │
│   │   ├── __init__.py
│   │   │   # Vacío.
│   │   │
│   │   ├── test_timing_attack.py
│   │   │   # Tests del archivo src/side_channel/attacks/timing_attack.py
│   │   │   # Verifica:
│   │   │   #   - que compare_vulnerable muestra varianza de tiempo
│   │   │   #     estadísticamente significativa entre inputs distintos
│   │   │   #   - que el ataque puede reconstruir al menos el primer byte
│   │   │
│   │   ├── test_constant_time.py
│   │   │   # Tests del archivo src/side_channel/countermeasures/constant_time.py
│   │   │   # Verifica:
│   │   │   #   - que compare_ct devuelve True con valores iguales
│   │   │   #   - que compare_ct devuelve False con valores distintos
│   │   │   #   - que la varianza de tiempo es menor que en compare_vulnerable
│   │   │
│   │   └── test_countermeasures.py
│   │       # Tests de masking.py y shuffling.py
│   │       # Verifica:
│   │       #   - que mask/unmask son inversas entre sí
│   │       #   - que el dato enmascarado no revela el dato original
│   │
│   ├── test_zkp/
│   │   │
│   │   ├── __init__.py
│   │   │   # Vacío.
│   │   │
│   │   ├── test_groth16.py
│   │   │   # Tests del archivo src/zkp/groth16_demo.py
│   │   │   # Verifica:
│   │   │   #   - que verify devuelve True con prueba válida
│   │   │   #   - que verify devuelve False con prueba alterada
│   │   │   #   - que el prover no puede hacer trampa con un input falso
│   │   │
│   │   └── test_plonk.py
│   │       # Tests del archivo src/zkp/plonk_demo.py
│   │       # Mismas verificaciones que test_groth16.py pero con PlonK.
│   │
│   └── test_fhe/
│       │
│       ├── __init__.py
│       │   # Vacío.
│       │
│       ├── test_tenseal_ckks.py
│       │   # Tests del archivo src/fhe/tenseal_demo/ckks_basic.py
│       │   # Verifica:
│       │   #   - que suma cifrada ≈ suma en claro (tolerancia float)
│       │   #   - que producto punto cifrado ≈ producto punto en claro
│       │   #   - que multiplicar por matriz cifrada ≈ resultado en claro
│       │
│       ├── test_tenseal_bfv.py
│       │   # Tests del archivo src/fhe/tenseal_demo/bfv_basic.py
│       │   # Verifica:
│       │   #   - que suma cifrada == suma en claro (exacto, sin tolerancia)
│       │   #   - que multiplicación cifrada == multiplicación en claro
│       │
│       └── test_concrete_basic.py
│           # Tests del archivo src/fhe/concrete_demo/basic_function.py
│           # Verifica:
│           #   - que la función compilada produce el mismo resultado que
│           #     la función original en claro
│           #   - que el circuito generado es válido y ejecutable
│
│
│
├── notebooks/
│   # Cuadernos Jupyter para exploración interactiva.
│   # No son parte del código del proyecto, son herramientas de estudio.
│   │
│   ├── 01_lwe_ring_lwe_exploración.ipynb
│   │   # Exploración matemática de LWE y Ring-LWE con NumPy.
│   │   # Qué contiene:
│   │   #   - Generar instancias del problema LWE y visualizar el ruido
│   │   #   - Construir el anillo Z[x]/(x^n + 1) manualmente
│   │   #   - Mostrar por qué es difícil recuperar s de (A, As+e)
│   │
│   ├── 02_ml_kem_flujo_completo.ipynb
│   │   # Demostración paso a paso del flujo completo de ML-KEM.
│   │   # Qué contiene:
│   │   #   - KeyGen, Encaps, Decaps con logging detallado
│   │   #   - Inspección de tamaños de clave y ciphertext por parameter set
│   │   #   - Comparativa de rendimiento entre ML-KEM-512/768/1024
│   │
│   ├── 03_timing_attack_demo.ipynb
│   │   # Demo visual del timing attack con gráficas.
│   │   # Qué contiene:
│   │   #   - Medir tiempos de compare_vulnerable vs compare_ct con 10000 muestras
│   │   #   - Graficar la correlación tiempo vs bytes correctos
│   │   #   - Mostrar que compare_ct elimina la correlación
│   │
│   ├── 04_ckks_step_by_step.ipynb
│   │   # Exploración de CKKS con TenSEAL.
│   │   # Qué contiene:
│   │   #   - Cifrar y descifrar un vector de floats
│   │   #   - Suma, producto punto y multiplicación matricial cifradas
│   │   #   - Medir la pérdida de precisión (error de aproximación)
│   │
│   └── 05_groth16_circuito_basico.ipynb
│       # Demo interactivo de un circuito Groth16 con zksnake.
│       # Qué contiene:
│       #   - Definir un circuito simple (x^2 == y) paso a paso
│       #   - Trusted setup, generación de prueba y verificación
│       #   - Mostrar que el verifier no obtiene x, solo sabe que x^2 == y
│
│
│
├── docs/
│   # Documentación teórica. No es código. Es lectura de apoyo.
│   │
│   ├── teoria/
│   │   │
│   │   ├── 01_amenaza_cuantica.md
│   │   │   # Explica qué rompe una computadora cuántica y por qué.
│   │   │   # Contenido: Shor (RSA/ECC), Grover (AES-128 → 64 bits),
│   │   │   # cuándo se espera el primer CRQC relevante.
│   │   │
│   │   ├── 02_lwe_ring_lwe.md
│   │   │   # Explica los problemas matemáticos base de ML-KEM y ML-DSA.
│   │   │   # Contenido: definición formal de LWE, Ring-LWE, Module-LWE,
│   │   │   # por qué son difíciles para computadoras cuánticas.
│   │   │
│   │   ├── 03_side_channels.md
│   │   │   # Explica qué es un side-channel y por qué importa en Python.
│   │   │   # Contenido: timing attack, Minerva attack, constant-time,
│   │   │   # por qué Python puro no puede ser constant-time en aritmética.
│   │   │
│   │   ├── 04_zkp_zksnarks.md
│   │   │   # Explica qué es una prueba de conocimiento cero.
│   │   │   # Contenido: concepto ZKP, R1CS, QAP, Groth16, trusted setup,
│   │   │   # para qué sirve en la práctica (autenticación anónima, privacidad).
│   │   │
│   │   └── 05_fhe.md
│   │       # Explica qué es FHE y cuándo usarlo.
│   │       # Contenido: diferencia entre BFV (exacto) y CKKS (aproximado),
│   │       # bootstrapping, limitaciones actuales de rendimiento,
│   │       # casos de uso reales (ML sobre datos sensibles, cloud computing).
│   │
│   └── referencias/
│       │
│       ├── FIPS_203_ML-KEM.pdf    # (descargar de nvlpubs.nist.gov/nistpubs/fips/nist.fips.203.pdf)
│       ├── FIPS_204_ML-DSA.pdf    # (descargar de nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf)
│       ├── FIPS_205_SLH-DSA.pdf   # (descargar de csrc.nist.gov/pubs/fips/205/final)
│       └── links.md
│           # Archivo con todos los links útiles organizados por tema.
│           # Contenido: papers, repos GitHub, guías y blogs de referencia.
│
│
│
└── scripts/
    # Scripts de utilidad para medir rendimiento.
    # No son tests: no tienen assert. Solo miden y reportan.
    │
    ├── benchmark_pqc.py
    │   # Mide el tiempo de KeyGen, Encaps/Sign y Decaps/Verify para
    │   # ML-KEM-512/768/1024 y ML-DSA-44/65/87 y los compara con
    │   # RSA-2048 y ECDSA P-256 de la librería cryptography.
    │   # Genera una tabla con tiempos en milisegundos.
    │
    ├── benchmark_fhe.py
    │   # Mide el tiempo de cifrado, operación y descifrado en
    │   # TenSEAL (CKKS y BFV) y Concrete (TFHE).
    │   # Genera una tabla comparando los tres esquemas FHE.
    │
    └── timing_measurement.py
        # Mide estadísticamente la diferencia de timing entre
        # compare_vulnerable y compare_ct con 100000 muestras.
        # Genera histogramas y calcula si la diferencia es
        # estadísticamente significativa (t-test).


================================================================================
  ORDEN DE IMPLEMENTACIÓN RECOMENDADO
================================================================================

Semana 1:
  1. src/pqc/kem/ml_kem.py              → flujo KEM básico
  2. src/pqc/signatures/ml_dsa.py       → flujo firma básico
  3. tests/test_pqc/test_ml_kem.py      → tests del KEM
  4. tests/test_pqc/test_ml_dsa.py      → tests de firma

Semana 2:
  5. src/pqc/kem/hybrid_kem.py          → KEM híbrido
  6. src/pqc/utils/key_serialization.py → serialización
  7. src/side_channel/vulnerable/aes_vulnerable.py
  8. src/side_channel/attacks/timing_attack.py
  9. src/side_channel/countermeasures/constant_time.py
  10. tests/test_side_channel/          → todos los tests de side-channel

Semana 3:
  11. src/zkp/groth16_demo.py           → circuito + prueba + verificación
  12. tests/test_zkp/test_groth16.py
  13. src/fhe/tenseal_demo/ckks_basic.py
  14. src/fhe/tenseal_demo/bfv_basic.py
  15. tests/test_fhe/test_tenseal_ckks.py
  16. tests/test_fhe/test_tenseal_bfv.py

Semana 4:
  17. src/fhe/concrete_demo/basic_function.py
  18. tests/test_fhe/test_concrete_basic.py
  19. notebooks/                        → exploración
  20. scripts/benchmark_*.py            → benchmarks
