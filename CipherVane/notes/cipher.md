Guía de Referencia Técnica, Proyectos Similares y Snippets — CipherVane

Este documento consolida la documentación oficial de las librerías estándar y de terceros utilizadas en **CipherVane**, proyectos de código abierto con arquitecturas afines (mTLS, PKI dinámica y protocolos basados en curvas elípticas) y los fragmentos de código de referencia organizados por módulo.

---

## 1. Documentación Oficial y Estándares (RFC)

### Librería `cryptography` (PyCA)
* **Primitivas de Curvas Elípticas (ECC, ECDSA, ECDH):** [https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ec/](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ec/)
  * *Uso en el proyecto:* Generación de claves en la curva `SECP256R1`, firmas digitales ECDSA y negociación de secretos compartidos ECDH/ECDHE.
* **Funciones de Derivación de Claves (HKDF):** [https://cryptography.io/en/latest/hazmat/primitives/key-derivation-functions/](https://cryptography.io/en/latest/hazmat/primitives/key-derivation-functions/)
  * *Uso en el proyecto:* Extracción y expansión de material criptográfico mediante `HKDF-SHA256`.
* **Tutorial y Referencia X.509 (PKI):** [https://cryptography.io/en/latest/x509/tutorial/](https://cryptography.io/en/latest/x509/tutorial/)
  * *Uso en el proyecto:* Creación de jerarquías de certificación (Root CA $\rightarrow$ Intermediate CA $\rightarrow$ Leaf Certificates) y extensiones críticas (`BasicConstraints`, `KeyUsage`, `ExtendedKeyUsage`, `SubjectAlternativeName`).
* **Verificación de Cadenas X.509 (`PolicyBuilder` y `Store`):** [https://cryptography.io/en/latest/x509/verification/](https://cryptography.io/en/latest/x509/verification/)
  * *Uso en el proyecto:* Validación programática de cadenas de confianza sin depender exclusivamente del almacén del sistema operativo.

### Librería Estándar de Python
* **Módulo `ssl` (TLS/SSL wrapper):** [https://docs.python.org/3/library/ssl.html](https://docs.python.org/3/library/ssl.html)
  * *Uso en el proyecto:* Configuración de `SSLContext`, exigencia de certificados mutuos (`ssl.CERT_REQUIRED`) y encapsulamiento de sockets (`wrap_socket`).
* **Módulo `select` (Multiplexado I/O):** [https://docs.python.org/3/library/select.html](https://docs.python.org/3/library/select.html)
  * *Uso en el proyecto:* Retransmisión bidireccional no bloqueante en el núcleo del túnel.
* **Módulo `asyncio` (E/S Asíncrona):** [https://docs.python.org/3/library/asyncio.html](https://docs.python.org/3/library/asyncio.html)

---

## 2. Proyectos Relacionados en GitHub (Referencia Arquitectónica)

Estos repositorios implementan patrones reales de mTLS, emisión de certificados X.509 en tiempo de ejecución o protocolos de transporte basados en curvas elípticas en Python:

1. **`plizonczyk/noiseprotocol`**
   * **Enlace:** [https://github.com/plizonczyk/noiseprotocol](https://github.com/plizonczyk/noiseprotocol)
   * **Relación con CipherVane:** Implementación pura en Python 3 del *Noise Protocol Framework* utilizando la librería `cryptography`. Es la referencia directa de cómo estructurar handshakes autenticados con curvas elípticas, intercambio Diffie-Hellman efímero y derivación de claves simétricas paso a paso.
2. **`jose-pr/netproxy`**
   * **Enlace:** [https://github.com/jose-pr/netproxy](https://github.com/jose-pr/netproxy)
   * **Relación con CipherVane:** Servidor proxy y túnel basado en `asyncio` con soporte nativo para **mTLS** (autenticación mutua por certificado de cliente). Muestra una excelente separación de responsabilidades entre gestión de credenciales, reglas de enrutamiento, manejo de excepciones de red y túneles TLS.
3. **`julien-duponchelle/asyncio-https-proxy`**
   * **Enlace:** [https://github.com/julien-duponchelle/asyncio-https-proxy](https://github.com/julien-duponchelle/asyncio-https-proxy)
   * **Relación con CipherVane:** Proxy asíncrono ligero cuya única dependencia externa es `cryptography`. Gestiona su propia Autoridad Certificadora (CA) interna para emitir y firmar certificados dinámicamente en memoria, similar a la lógica de `capa_cripto/certs.py`.

---

## 3. Snippets de Referencia Ordenados por Módulo

### 📂 `CipherVane/capa_cripto/crypto.py`
*(Generación de pares de claves ECC y serialización/carga en formato PEM)*

```python
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import (
    load_pem_private_key,
    load_pem_public_key,
)

# Generar par de claves ECC (P-256)
private_key = ec.generate_private_key(ec.SECP256R1())
public_key  = private_key.public_key()

# Serializar clave privada sin passphrase (PKCS#8)
pem_privada = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption()
)

# Serializar clave privada con passphrase
pem_privada_enc = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.BestAvailableEncryption(b"passphrase")
)

# Serializar clave pública (SubjectPublicKeyInfo)
pem_publica = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)

# Cargar claves desde PEM
private_key     = load_pem_private_key(pem_privada, password=None)
private_key_enc = load_pem_private_key(pem_privada_enc, password=b"passphrase")
public_key      = load_pem_public_key(pem_publica)
```

---

### 📂 `CipherVane/capa_cripto/vert_crypt.py`
*(Firma digital y verificación de autenticidad mediante ECDSA)*

```python
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.exceptions import InvalidSignature

# Firmar datos
data = b"datos a firmar"
signature = private_key.sign(data, ec.ECDSA(hashes.SHA256()))

# Verificar firma
try:
    public_key.verify(signature, data, ec.ECDSA(hashes.SHA256()))
    # Si no lanza excepción -> firma válida
except InvalidSignature:
    # Firma inválida o datos alterados
    pass
```

---

### 📂 `CipherVane/capa_cripto/exchange.py`
*(Intercambio de claves ECDH/ECDHE y derivación de clave de sesión con HKDF)*

```python
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

# ECDH estático
shared_secret = private_key_a.exchange(ec.ECDH(), public_key_b)

# ECDHE (efímero) + HKDF para derivar clave simétrica de 32 bytes (AES-256)
efimera_priv = ec.generate_private_key(ec.SECP256R1())
efimera_pub  = efimera_priv.public_key()

shared_secret_efimero = efimera_priv.exchange(ec.ECDH(), peer_public_key)

clave_simetrica = HKDF(
    algorithm=hashes.SHA256(),
    length=32,
    salt=None,
    info=b"tunnel handshake",
).derive(shared_secret_efimero)
```

---

### 📂 `CipherVane/capa_cripto/certs.py`
*(Construcción de la jerarquía X.509: Root CA, Intermediate CA y Certificados Leaf)*

```python
import datetime
from ipaddress import ip_address
from cryptography import x509
from cryptography.x509 import DNSName, IPAddress
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

# 1. CA Raíz autofirmada
clave_ca = ec.generate_private_key(ec.SECP256R1())
subject_ca = issuer_ca = x509.Name([
    x509.NameAttribute(NameOID.COMMON_NAME, "Mi CA Raiz"),
])

cert_ca = (
    x509.CertificateBuilder()
    .subject_name(subject_ca)
    .issuer_name(issuer_ca)
    .public_key(clave_ca.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
    .not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=3650))
    .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
    .add_extension(
        x509.KeyUsage(
            digital_signature=True, content_commitment=False, key_encipherment=False,
            data_encipherment=False, key_agreement=False, key_cert_sign=True,
            crl_sign=True, encipher_only=False, decipher_only=False,
        ),
        critical=True,
    )
    .add_extension(x509.SubjectKeyIdentifier.from_public_key(clave_ca.public_key()), critical=False)
    .sign(clave_ca, hashes.SHA256())
)

# 2. CA Intermedia (path_length=0)
clave_ca_int = ec.generate_private_key(ec.SECP256R1())
subject_int = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Mi CA Intermedia")])

cert_ca_int = (
    x509.CertificateBuilder()
    .subject_name(subject_int)
    .issuer_name(cert_ca.subject)
    .public_key(clave_ca_int.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
    .not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1825))
    .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
    .add_extension(
        x509.KeyUsage(
            digital_signature=True, content_commitment=False, key_encipherment=False,
            data_encipherment=False, key_agreement=False, key_cert_sign=True,
            crl_sign=True, encipher_only=False, decipher_only=False,
        ),
        critical=True,
    )
    .add_extension(x509.SubjectKeyIdentifier.from_public_key(clave_ca_int.public_key()), critical=False)
    .add_extension(
        x509.AuthorityKeyIdentifier.from_issuer_subject_key_identifier(
            cert_ca.extensions.get_extension_for_class(x509.SubjectKeyIdentifier).value
        ),
        critical=False,
    )
    .sign(clave_ca, hashes.SHA256())
)

# 3. Certificado Servidor (Leaf con SERVER_AUTH y SAN)
clave_servidor = ec.generate_private_key(ec.SECP256R1())
subject_srv = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "servidor")])

cert_servidor = (
    x509.CertificateBuilder()
    .subject_name(subject_srv)
    .issuer_name(cert_ca_int.subject)
    .public_key(clave_servidor.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
    .not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=365))
    .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
    .add_extension(
        x509.KeyUsage(
            digital_signature=True, content_commitment=False, key_encipherment=True,
            data_encipherment=False, key_agreement=False, key_cert_sign=False,
            crl_sign=False, encipher_only=False, decipher_only=False,
        ),
        critical=True,
    )
    .add_extension(x509.ExtendedKeyUsage([x509.ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
    .add_extension(
        x509.SubjectAlternativeName([DNSName("localhost"), IPAddress(ip_address("127.0.0.1"))]),
        critical=False,
    )
    .add_extension(x509.SubjectKeyIdentifier.from_public_key(clave_servidor.public_key()), critical=False)
    .add_extension(
        x509.AuthorityKeyIdentifier.from_issuer_subject_key_identifier(
            cert_ca_int.extensions.get_extension_for_class(x509.SubjectKeyIdentifier).value
        ),
        critical=False,
    )
    .sign(clave_ca_int, hashes.SHA256())
)

# 4. Certificado Cliente (Leaf con CLIENT_AUTH)
clave_cliente = ec.generate_private_key(ec.SECP256R1())
subject_cli = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "cliente")])

cert_cliente = (
    x509.CertificateBuilder()
    .subject_name(subject_cli)
    .issuer_name(cert_ca_int.subject)
    .public_key(clave_cliente.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
    .not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=365))
    .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
    .add_extension(x509.ExtendedKeyUsage([x509.ExtendedKeyUsageOID.CLIENT_AUTH]), critical=False)
    .add_extension(x509.SubjectAlternativeName([DNSName("cliente")]), critical=False)
    .add_extension(x509.SubjectKeyIdentifier.from_public_key(clave_cliente.public_key()), critical=False)
    .add_extension(
        x509.AuthorityKeyIdentifier.from_issuer_subject_key_identifier(
            cert_ca_int.extensions.get_extension_for_class(x509.SubjectKeyIdentifier).value
        ),
        critical=False,
    )
    .sign(clave_ca_int, hashes.SHA256())
)

# 5. Exportación a PEM
def escribir_cert(ruta, cert):
    with open(ruta, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))

def escribir_clave(ruta, clave, password=None):
    algoritmo = (
        serialization.BestAvailableEncryption(password)
        if password else serialization.NoEncryption()
    )
    with open(ruta, "wb") as f:
        f.write(clave.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=algoritmo,
        ))

def escribir_cadena_ca(ruta, *certs):
    with open(ruta, "wb") as f:
        for cert in certs:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
```

---

### 📂 `CipherVane/capa_cripto/estates.py`
*(Verificación de cadenas de certificados mediante almacenes de confianza)*

```python
from cryptography.x509 import DNSName
from cryptography.x509.verification import PolicyBuilder, Store

store    = Store([cert_ca])
builder  = PolicyBuilder().store(store)
verifier = builder.build_server_verifier(DNSName("localhost"))

# Devuelve la cadena completa si es válida o lanza excepción si falla
cadena = verifier.verify(cert_servidor, [cert_ca_int])
```

---

### 📂 `CipherVane/capa_red/tls_context.py`
*(Fábrica de contextos SSLContext para autenticación mutua mTLS)*

```python
import ssl

def crear_contexto_servidor(certfile, keyfile, cafile):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile, keyfile)
    ctx.load_verify_locations(cafile)
    ctx.verify_mode = ssl.CERT_REQUIRED
    return ctx

def crear_contexto_cliente(certfile, keyfile, cafile):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.load_cert_chain(certfile, keyfile)
    ctx.load_verify_locations(cafile)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_REQUIRED
    return ctx
```

---

### 📂 `CipherVane/capa_red/socket_srv.py` y `socket_cli.py`
*(Conexión, aceptación de sockets TLS e inspección de certificados)*

```python
import socket
import ssl

# Servidor
def arrancar_servidor(ctx, host, puerto):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, puerto))
    srv.listen(5)

    raw_conn, addr = srv.accept()
    ssl_conn = ctx.wrap_socket(raw_conn, server_side=True)
    return ssl_conn, addr

# Cliente
def conectar_cliente(ctx, host, puerto):
    raw = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    ssl_conn = ctx.wrap_socket(raw, server_side=False, server_hostname=host)
    ssl_conn.connect((host, puerto))
    return ssl_conn

# Inspección del Common Name del peer
def obtener_cn_peer(ssl_conn):
    cert = ssl_conn.getpeercert()
    if not cert:
        return None
    subject = dict(x[0] for x in cert["subject"])
    return subject.get("commonName")
```

---

### 📂 `CipherVane/capa_red/relay.py`
*(Bucle de retransmisión bidireccional no bloqueante con `select`)*

```python
import select
import socket

def relay(sock_a, sock_b, bufsize=4096):
    while True:
        legibles, _, _ = select.select([sock_a, sock_b], [], [])
        for src in legibles:
            dst = sock_b if src is sock_a else sock_a
            data = src.recv(bufsize)
            if not data:
                return
            dst.sendall(data)

def cerrar(ssl_conn):
    try:
        ssl_conn.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass
    finally:
        ssl_conn.close()
```

---

### 📂 `CipherVane/capa_app/exceptions.py` y `logging.py`
*(Excepciones de dominio y configuración centralizada de logs)*

```python
# exceptions.py
class CipherVaneError(Exception):
    """Excepción base del sistema CipherVane."""
    pass

class HandshakeError(CipherVaneError):
    """Falla durante el intercambio criptográfico o verificación mTLS."""
    pass

class TunnelError(CipherVaneError):
    """Error crítico en el transporte de datos del túnel."""
    pass

# logging.py
import logging

def configurar_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    return logging.getLogger("CipherVane")
