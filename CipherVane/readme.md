CipherVane
Túnel mTLS sobre ECC SECP256R1 con PKI jerárquica propia (Root CA → Intermediate CA → Leaf certs), derivación de clave ECDHE/HKDF y almacenamiento de identidad cifrado con Argon2id + ChaCha20-Poly1305.

Requisitos
Python 3.10+
cryptography >= 41.0.0
argon2-cffi
pip install cryptography argon2-cffi
Uso
python main.py <modo>
Modos
Modo	Descripción
setup	Genera identidad (passphrase + claves) y la PKI completa
servidor	Levanta el servidor mTLS en localhost:9443
cliente	Conecta al servidor mTLS y envía un mensaje de prueba
Flujo típico
# 1. Primera vez: generar identidad y certificados
python main.py setup

# 2. En una terminal: iniciar servidor
python main.py servidor

# 3. En otra terminal: conectar cliente
python main.py cliente
Los archivos PEM se generan en el directorio de trabajo:

ca_root.pem       ca_root_key.pem
ca_int.pem        ca_int_key.pem
server.pem        server_key.pem
client.pem        client_key.pem
chain.pem
Archivos del proyecto
main.py
Punto de entrada. Despacha los tres modos (setup, servidor, cliente). Verifica si los PEM ya existen antes de regenerar la PKI. Orquesta el ciclo completo: contexto TLS → socket → relay → cierre.

certs.py
Motor PKI X.509. Construye la jerarquía completa de certificados usando cryptography:

build_ca_root() → Root CA autofirmada. BasicConstraints(ca=True, path_length=None).
build_ca_intermedia(cert_ca, clave_ca) → Intermediate CA firmada por Root. BasicConstraints(ca=True, path_length=0).
build_cert_servidor(cert_int, clave_int) → Leaf con ExtendedKeyUsage(SERVER_AUTH) y SAN localhost.
build_cert_cliente(cert_int, clave_int) → Leaf con ExtendedKeyUsage(CLIENT_AUTH).
escribir_cert, escribir_clave, escribir_cadena_ca → Escritura PEM a disco con manejo de FileNotFoundError / PermissionError.
verificar_cadena(cert_srv, cert_int, cert_ca, dns_name) → Validación criptográfica con PolicyBuilder + Store (sin depender del stack SSL del SO).
generar_pki() → Orquesta todo lo anterior: genera, escribe y verifica la PKI completa.
Todas las funciones de construcción retornan (cert, key). La firma siempre usa la clave del emisor padre.

crypto.py
Generación de par de claves ECC SECP256R1 y serialización PKCS#8/SPKI en PEM.

vert_crypt.py
Firma y verificación ECDSA-SHA256. Usa ec.ECDSA(hashes.SHA256()).

exchange.py
Derivación de material de clave simétrica local. Genera un par efímero, hace ECDH consigo mismo y aplica HKDF-SHA256 para obtener 32 bytes de clave. Diseño intencional: no es un intercambio con par remoto, sino derivación de clave de sesión local.

tls_context.py
context(certfile, keyfile, cafile) → SSLContext para el servidor. PROTOCOL_TLS_SERVER + CERT_REQUIRED.
create_context(certfile, keyfile, cafile) → SSLContext para el cliente. PROTOCOL_TLS_CLIENT + CERT_REQUIRED.
Ambos lados exigen certificado válido (mTLS estricto).

socket_srv.py
server(ctx, host, port) → Acepta una conexión TLS entrante. Retorna (ssl_conn, addr).
server_client(ctx, host, port) → Establece conexión TLS saliente. Retorna ssl_conn.
cn_pert(ssl_conn) → Extrae el CN del certificado del par autenticado.
relay.py
relay(sock_a, sock_b) → Bucle bidireccional con select.select. Sin hilos. Termina en EOF.
cerrar(ssl_conn) → Cierre limpio del socket SSL.
passwds.py
Almacenamiento seguro de passphrase:

Derivación de clave con Argon2id (parametrización memory-hard).
Cifrado ChaCha20-Poly1305 (AEAD) para la passphrase en reposo.
encrypt_passwds / decrypt_passwds.
identity.py
Ciclo de vida de la identidad del nodo:

save_passwds / load_passwds → Persistencia de passphrase cifrada.
save_keys / load_key → Persistencia de claves ECC.
main() → Punto de entrada del flujo de setup de identidad.
exceptions.py
Jerarquía de excepciones del sistema con contexto de archivo vía inspect.currentframe():

BaseExcept → Base con metadata de localización.
PassError, EncryptErrno, DecryptErr, keyGenerateError.
logger.py
Sistema de logging con 5 FileHandler por nivel (INFO, WARNING, ERROR, CRITICAL, DEBUG). Decoradores:

@base → Registra nombre de función, variables locales y tiempo de ejecución.
@timer → Mide duración de la función.
PKI — jerarquía de confianza
Root CA  (autofirmada, path_length=None)
  └── Intermediate CA  (path_length=0, firmada por Root)
        ├── server.pem  (SERVER_AUTH, SAN: localhost)
        └── client.pem  (CLIENT_AUTH)
Verificación de cadena programática con cryptography.x509.verification.PolicyBuilder:

store = Store([cert_ca_root])
verifier = PolicyBuilder().store(store).build_server_verifier(DNSName("localhost"))
verifier.verify(cert_servidor, [cert_intermedio])
Handshake mTLS
Cliente                                          Servidor
  │── ClientHello ────────────────────────────────>│
  │<── ServerHello + CertServidor + CertRequest ───│
  │ [valida cert servidor contra CA]               │
  │── CertCliente + CertVerify ──────────────────>│
  │                        [valida cert cliente]   │
  │<──────── ECDHE key exchange ────────────────>│
  │════════════════ TÚNEL mTLS ══════════════════│
Ambos extremos presentan certificado. El servidor rechaza conexiones sin certificado de cliente válido (CERT_REQUIRED).

Fundamentos criptográficos
Curva: SECP256R1 (NIST P-256). Ecuación: y² ≡ x³ + ax + b (mod p).

ECDSA: Firma (r, s) con nonce efímero k por mensaje. Verificación sin clave privada.

ECDHE: Par efímero por sesión. Secreto compartido = coordenada x del punto d_A · Q_B. Forward secrecy.

HKDF-SHA256 (RFC 5869):

Extract: PRK = HMAC-SHA256(salt, secreto_ECDH)
Expand: K_sym = HMAC-SHA256(PRK, info || 0x01)[:32]
Argon2id: KDF memory-hard para derivar clave de cifrado de passphrase.

ChaCha20-Poly1305: AEAD. Confidencialidad + integridad para passphrase en reposo.

Logs
Cada nivel escribe en su propio archivo en el directorio de trabajo:

info.log   warning.log   error.log   critical.log   debug.log
