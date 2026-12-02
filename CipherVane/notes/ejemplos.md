CipherVane --- Guía de referencias, documentación y ejemplos genéricos

**Objetivo:** reunir proyectos de referencia, documentación oficial,
ubicaciones concretas del código y ejemplos aislados para estudiar cada
archivo de CipherVane.

Los ejemplos son genéricos y no constituyen una implementación completa
de CipherVane. No deben copiarse sin comprobar que corresponden al
diseño, las versiones y los requisitos reales del proyecto.

------------------------------------------------------------------------

## 1. Cómo utilizar esta guía

Para cada archivo:

1.  Lee primero la documentación oficial de la API utilizada.
2.  Consulta el repositorio de referencia y localiza el patrón indicado.
3.  Compara el comportamiento con el código actual de CipherVane.
4.  Revisa los estándares RFC cuando corresponda.
5.  Utiliza los ejemplos para entender una operación aislada, no para
    reemplazar automáticamente el código del proyecto.

**Prioridad de fuentes:** documentación oficial, estándares RFC,
repositorios originales, pruebas automatizadas y documentación técnica
complementaria.

Un repositorio de referencia no equivale a una auditoría de seguridad.
Comprueba su mantenimiento, versión, licencia y alcance antes de
reutilizar código.

## 2. Repositorios principales

### PyCA Cryptography

-   GitHub: https://github.com/pyca/cryptography
-   Documentación: https://cryptography.io/en/latest/
-   Tests: https://github.com/pyca/cryptography/tree/main/tests

Referencia principal para ECC, ECDSA, ECDH, HKDF, serialización PEM y
X.509.

### noiseprotocol

-   GitHub: https://github.com/plizonczyk/noiseprotocol
-   Documentación enlazada por el proyecto:
    https://noiseprotocol.readthedocs.io/
-   Especificación: https://noiseprotocol.org/noise.html

Referencia para handshakes, estados criptográficos, intercambio DH y
derivación de claves. Noise es distinto de TLS; sus patrones no se
insertan directamente en mTLS sin definir un protocolo y una propiedad
de seguridad concretos.

### asyncio-https-proxy

-   GitHub: https://github.com/julien-duponchelle/asyncio-https-proxy
-   Documentación enlazada por el proyecto:
    https://asyncio-https-proxy.readthedocs.io/en/latest/

Referencia para proxy HTTPS, conexiones asíncronas y gestión de
certificados. Un proxy de interceptación HTTPS no equivale a un relay
TCP transparente.

### netproxy

-   GitHub: https://github.com/jose-pr/netproxy

Referencia propuesta para estudiar proxy, enrutamiento y conexiones
TLS/mTLS. Verifica el estado actual del repositorio, sus ramas,
documentación y archivos antes de basarte en una implementación
concreta.

### python-mtls

-   GitHub: https://github.com/jaemsz/python-mtls
-   Ejemplo de certificados:
    https://github.com/jaemsz/python-mtls/blob/main/generate_certs.sh
-   Ejemplo de proxy:
    https://github.com/jaemsz/python-mtls/blob/main/proxy.py
-   README: https://github.com/jaemsz/python-mtls/blob/main/README.md

Ejemplo educativo para observar certificados, CA y un proxy con
autenticación mutua. No debe considerarse una implementación auditada ni
una referencia normativa.

### CPython

-   `ssl.py`: https://github.com/python/cpython/blob/main/Lib/ssl.py
-   `socket.py`:
    https://github.com/python/cpython/blob/main/Lib/socket.py
-   `logging`:
    https://github.com/python/cpython/blob/main/Lib/logging/**init**.py
-   `selectors`:
    https://github.com/python/cpython/blob/main/Lib/selectors.py
-   Documentación SSL:
    https://github.com/python/cpython/blob/main/Doc/library/ssl.rst

Referencia para las APIs de la biblioteca estándar.

### Referencias complementarias de transporte

-   select: https://docs.python.org/3/library/select.html
-   selectors: https://docs.python.org/3/library/selectors.html
-   asyncio: https://docs.python.org/3/library/asyncio.html
-   socket: https://docs.python.org/3/library/socket.html

No asumas que todos los proyectos llamados `wstunnel` o `pproxy` están
escritos en Python o implementan el mismo modelo. Comprueba lenguaje,
versión y alcance.

------------------------------------------------------------------------

# 3. Referencias por archivo

## 3.1 `CipherVane/capa_cripto/crypto.py`

**Responsabilidad:** generación de pares ECC y serialización/carga de
claves PEM.

### Documentación

-   ECC:
    https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ec/
-   Serialización:
    https://cryptography.io/en/latest/hazmat/primitives/asymmetric/serialization/
-   Tests PyCA:
    https://github.com/pyca/cryptography/tree/main/tests/hazmat/primitives

### Patrones que debes localizar

  -----------------------------------------------------------------------
  API                                 Qué estudiar
  ----------------------------------- -----------------------------------
  `ec.generate_private_key()`         Generación de clave privada

  `private_key.public_key()`          Obtención de clave pública

  `private_bytes()`                   Serialización de clave privada

  `public_bytes()`                    Serialización de clave pública

  `load_pem_private_key()`            Carga de clave privada PEM

  `load_pem_public_key()`             Carga de clave pública PEM

  `BestAvailableEncryption()`         Protección de clave privada
                                      serializada
  -----------------------------------------------------------------------

### Ejemplo genérico

``` python
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization

private_key = ec.generate_private_key(ec.SECP256R1())
public_key = private_key.public_key()

private_pem = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
)

public_pem = public_key.public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo,
)
```

El ejemplo muestra generación y serialización. `NoEncryption()` ilustra
la API; no implica que sea apropiado guardar claves privadas sin
protección.

**Comparar:** curva, formato PEM, protección de claves, permisos de
archivos, errores y compatibilidad entre versiones.

## 3.2 `CipherVane/capa_cripto/vert_crypt.py`

**Responsabilidad:** firma digital y verificación ECDSA.

### Documentación

-   Firmas ECC:
    https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ec/#elliptic-curve-signatures
-   Hashes:
    https://cryptography.io/en/latest/hazmat/primitives/cryptographic-hashes/
-   Excepciones: https://cryptography.io/en/latest/exceptions/

### Patrones

  API                     Qué estudiar
  ----------------------- ----------------------------------
  `private_key.sign()`    Firma de datos
  `public_key.verify()`   Verificación
  `ec.ECDSA()`            Esquema ECDSA
  `hashes.SHA256()`       Función hash
  `InvalidSignature`      Firma inválida o datos alterados

### Ejemplo genérico

``` python
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.exceptions import InvalidSignature

private_key = ec.generate_private_key(ec.SECP256R1())
public_key = private_key.public_key()

message = b"mensaje de ejemplo"
signature = private_key.sign(message, ec.ECDSA(hashes.SHA256()))

try:
    public_key.verify(signature, message, ec.ECDSA(hashes.SHA256()))
except InvalidSignature:
    print("Firma no válida")
else:
    print("Firma válida")
```

**Comparar:** datos firmados, codificación, algoritmo hash, tratamiento
de `InvalidSignature` y pruebas con mensajes modificados.

## 3.3 `CipherVane/capa_cripto/exchange.py`

**Responsabilidad:** intercambio ECDH/ECDHE y derivación de claves
mediante HKDF.

### Documentación

-   ECDH:
    https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ec/#elliptic-curve-key-exchange-algorithm
-   HKDF:
    https://cryptography.io/en/latest/hazmat/primitives/key-derivation-functions/
-   RFC 5869: https://www.rfc-editor.org/rfc/rfc5869
-   Noise: https://noiseprotocol.org/noise.html
-   Repositorio: https://github.com/plizonczyk/noiseprotocol

### Patrones

  ----------------------------------------------------------------------------------------
  API/patrón                                           Qué estudiar
  ---------------------------------------------------- -----------------------------------
  `private_key.exchange(ec.ECDH(), peer_public_key)`   Secreto compartido

  Claves efímeras                                      Propiedades del intercambio efímero

  `HKDF(...).derive(secret)`                           Derivación de material de clave

  `info`                                               Separación contextual

  `salt`                                               Extracción y contexto de derivación
  ----------------------------------------------------------------------------------------

### Ejemplo genérico

``` python
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
import os

alice_private = ec.generate_private_key(ec.SECP256R1())
bob_private = ec.generate_private_key(ec.SECP256R1())

alice_secret = alice_private.exchange(ec.ECDH(), bob_private.public_key())
bob_secret = bob_private.exchange(ec.ECDH(), alice_private.public_key())

assert alice_secret == bob_secret

salt = os.urandom(32)
derived_key = HKDF(
    algorithm=hashes.SHA256(),
    length=32,
    salt=salt,
    info=b"example-session-context",
).derive(alice_secret)
```

En un protocolo real, ambas partes deben acordar y autenticar parámetros
y contexto de derivación. El secreto compartido no debe utilizarse
directamente como clave de aplicación. La gestión de claves efímeras,
nonces, autenticación y separación de claves debe estar definida por el
protocolo.

**Comparar:** secreto coincidente, claves efímeras, `salt`, `info` y
separación de contextos.

## 3.4 `CipherVane/capa_cripto/certs.py`

**Responsabilidad:** construcción de jerarquía X.509: Root CA,
Intermediate CA y certificados Leaf.

### Documentación y estándares

-   Tutorial X.509: https://cryptography.io/en/latest/x509/tutorial/
-   Referencia X.509: https://cryptography.io/en/latest/x509/reference/
-   RFC 5280: https://www.rfc-editor.org/rfc/rfc5280
-   RFC 2986: https://www.rfc-editor.org/rfc/rfc2986
-   Ejemplo python-mtls:
    https://github.com/jaemsz/python-mtls/blob/main/generate_certs.sh
-   Tutorial fuente PyCA:
    https://github.com/pyca/cryptography/blob/main/docs/x509/tutorial.rst

### Patrones

  API                               Qué estudiar
  --------------------------------- ----------------------------
  `x509.CertificateBuilder()`       Construcción
  `x509.BasicConstraints()`         Restricciones CA
  `x509.KeyUsage()`                 Usos de clave
  `x509.ExtendedKeyUsage()`         Uso servidor/cliente
  `x509.SubjectAlternativeName()`   Identidad DNS/IP
  `x509.SubjectKeyIdentifier()`     Identificador de clave
  `x509.AuthorityKeyIdentifier()`   Identificador de autoridad
  `.sign()`                         Firma
  `x509.random_serial_number()`     Número de serie

### Ejemplo genérico: certificado autofirmado de prueba

``` python
import datetime
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

key = ec.generate_private_key(ec.SECP256R1())
name = x509.Name([
    x509.NameAttribute(NameOID.COMMON_NAME, "example.test"),
])
now = datetime.datetime.now(datetime.timezone.utc)

certificate = (
    x509.CertificateBuilder()
    .subject_name(name)
    .issuer_name(name)
    .public_key(key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(now)
    .not_valid_after(now + datetime.timedelta(days=30))
    .add_extension(
        x509.BasicConstraints(ca=False, path_length=None),
        critical=True,
    )
    .add_extension(
        x509.SubjectAlternativeName([x509.DNSName("example.test")]),
        critical=False,
    )
    .sign(key, hashes.SHA256())
)
```

Este ejemplo crea un certificado de prueba autofirmado; no construye una
jerarquía CA completa.

**Comparar:** Root CA, Intermediate CA, Leaf, `path_length`, extensiones
críticas, EKU, SAN, fechas, seriales y firma.

## 3.5 `CipherVane/capa_cripto/estates.py`

**Responsabilidad:** verificación de cadenas de certificados mediante
almacenes de confianza.

### Documentación

-   X.509 Verification:
    https://cryptography.io/en/latest/x509/verification/
-   Código fuente de documentación:
    https://github.com/pyca/cryptography/blob/main/docs/x509/verification.rst
-   RFC 5280: https://www.rfc-editor.org/rfc/rfc5280

### Patrones

``` python
Store(...)
PolicyBuilder()
build_server_verifier(...)
build_client_verifier(...)
verifier.verify(...)
```

### Ejemplo genérico de estructura

``` python
from cryptography import x509
from cryptography.x509.verification import PolicyBuilder, Store

# Los certificados deben haberse obtenido y validado previamente.
store = Store([root_certificate])

verifier = (
    PolicyBuilder()
    .store(store)
    .build_server_verifier(x509.DNSName("service.example"))
)

verified_chain = verifier.verify(
    leaf_certificate,
    [intermediate_certificate],
)
```

**Comparar:** almacén de confianza, identidad DNS/IP, intermedios,
restricciones CA, propósito y momento de validación.

**Compatibilidad:** consulta la versión instalada de `cryptography`. La
API de verificación X.509 ha tenido consideraciones de estabilidad; no
asumas que todas las versiones ofrecen la misma interfaz.

------------------------------------------------------------------------

## 3.6 `CipherVane/capa_red/tls_context.py`

**Responsabilidad:** fábrica de contextos SSL para mTLS.

### Documentación y código

-   Python SSL: https://docs.python.org/3/library/ssl.html
-   `SSLContext`:
    https://docs.python.org/3/library/ssl.html#ssl.SSLContext
-   `load_cert_chain()`:
    https://docs.python.org/3/library/ssl.html#ssl.SSLContext.load_cert_chain
-   `load_verify_locations()`:
    https://docs.python.org/3/library/ssl.html#ssl.SSLContext.load_verify_locations
-   CPython `ssl.py`:
    https://github.com/python/cpython/blob/main/Lib/ssl.py
-   RFC 8446: https://www.rfc-editor.org/rfc/rfc8446

### Patrones

  API                         Qué estudiar
  --------------------------- ------------------------------------
  `ssl.SSLContext()`          Contexto TLS
  `ssl.PROTOCOL_TLS_SERVER`   Contexto servidor
  `ssl.PROTOCOL_TLS_CLIENT`   Contexto cliente
  `ssl.CERT_REQUIRED`         Exigir certificado peer
  `load_cert_chain()`         Certificado y clave local
  `load_verify_locations()`   CA de confianza
  `check_hostname`            Verificación de identidad servidor

### Ejemplo genérico: contexto cliente

``` python
import ssl

context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
context.load_cert_chain(
    certfile="client-cert.pem",
    keyfile="client-key.pem",
)
context.load_verify_locations(cafile="trusted-ca.pem")
context.check_hostname = True
context.verify_mode = ssl.CERT_REQUIRED
```

Para mTLS, el servidor también debe configurarse para exigir y validar
certificados de cliente.

**Comparar:** versiones TLS, certificados locales, CA confiable,
hostname y política de autenticación.

## 3.7 `CipherVane/capa_red/socket_srv.py`

**Responsabilidad:** servidor TCP, aceptación de sockets y
establecimiento TLS.

### Documentación y código

-   Socket: https://docs.python.org/3/library/socket.html
-   `bind()`:
    https://docs.python.org/3/library/socket.html#socket.socket.bind
-   `listen()`:
    https://docs.python.org/3/library/socket.html#socket.socket.listen
-   `accept()`:
    https://docs.python.org/3/library/socket.html#socket.socket.accept
-   `wrap_socket()`:
    https://docs.python.org/3/library/ssl.html#ssl.SSLContext.wrap_socket
-   CPython socket:
    https://github.com/python/cpython/blob/main/Lib/socket.py
-   Ejemplo proxy:
    https://github.com/jaemsz/python-mtls/blob/main/proxy.py

### Patrones

``` python
socket.socket()
setsockopt()
bind()
listen()
accept()
context.wrap_socket()
```

### Ejemplo genérico: TCP sin TLS

``` python
import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", 9000))
    server.listen(5)

    connection, address = server.accept()
    with connection:
        print("Conexión recibida:", address)
```

Este ejemplo solo muestra TCP, no TLS ni mTLS.

**Comparar:** ciclo de vida del socket, aceptación, handshake TLS,
concurrencia, timeouts y cierre ante excepciones.

## 3.8 `CipherVane/capa_red/socket_cli.py`

**Responsabilidad:** cliente TCP/TLS e inspección del certificado peer.

### Documentación y código

-   Socket: https://docs.python.org/3/library/socket.html
-   `create_connection()`:
    https://docs.python.org/3/library/socket.html#socket.create_connection
-   SSL: https://docs.python.org/3/library/ssl.html
-   `wrap_socket()`:
    https://docs.python.org/3/library/ssl.html#ssl.SSLContext.wrap_socket
-   `getpeercert()`:
    https://docs.python.org/3/library/ssl.html#ssl.SSLSocket.getpeercert
-   CPython SSL: https://github.com/python/cpython/blob/main/Lib/ssl.py

### Patrones

``` python
socket.create_connection()
context.wrap_socket()
server_hostname=...
ssl_socket.getpeercert()
```

### Ejemplo genérico: cliente TLS

``` python
import socket
import ssl

context = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)

with socket.create_connection(("example.com", 443)) as raw_socket:
    with context.wrap_socket(
        raw_socket,
        server_hostname="example.com",
    ) as tls_socket:
        print(tls_socket.version())
        print(tls_socket.getpeercert())
```

Este ejemplo muestra TLS de cliente con verificación de identidad del
servidor. No configura certificado cliente y, por tanto, no demuestra
mTLS.

**Comparar:** orden de conexión y envoltura TLS, hostname, CA confiable,
certificado cliente y errores.

## 3.9 `CipherVane/capa_red/relay.py`

**Responsabilidad:** retransmisión bidireccional entre dos sockets.

### Documentación y código

-   `select`: https://docs.python.org/3/library/select.html
-   `selectors`: https://docs.python.org/3/library/selectors.html
-   asyncio Streams:
    https://docs.python.org/3/library/asyncio-stream.html
-   asyncio Protocols:
    https://docs.python.org/3/library/asyncio-protocol.html
-   CPython selectors:
    https://github.com/python/cpython/blob/main/Lib/selectors.py
-   asyncio-https-proxy:
    https://github.com/julien-duponchelle/asyncio-https-proxy

### Patrones

``` python
select.select(...)
selectors.DefaultSelector()
sock.recv(...)
sock.sendall(...)
asyncio.open_connection(...)
asyncio.start_server(...)
```

### Ejemplo genérico: espera de sockets legibles

``` python
import select

readable, writable, exceptional = select.select(
    [socket_a, socket_b],
    [],
    [socket_a, socket_b],
)

for sock in readable:
    data = sock.recv(4096)
    if not data:
        print("El peer cerró su envío")
```

Este ejemplo solo muestra detección de sockets legibles. No es un relay
completo.

**Comparar:** retransmisión en ambas direcciones, EOF y half-close,
lecturas y escrituras parciales, backpressure, timeouts y cierre de
extremos.

No mezcles directamente el modelo bloqueante de `select` con el modelo
asíncrono de `asyncio`.

## 3.10 `CipherVane/capa_app/exceptions.py`

**Responsabilidad:** excepciones propias del dominio de CipherVane.

### Documentación

-   Excepciones definidas por usuario:
    https://docs.python.org/3/tutorial/errors.html#user-defined-exceptions
-   Excepciones incorporadas:
    https://docs.python.org/3/library/exceptions.html

### Ejemplo genérico

``` python
class ApplicationError(Exception):
    """Error base de la aplicación."""


class ConnectionError(ApplicationError):
    """Error relacionado con una conexión."""


class AuthenticationError(ApplicationError):
    """Error de autenticación."""
```

**Comparar:** jerarquía, significado de cada excepción, propagación y
conservación de la causa mediante `raise ... from ...`.

## 3.11 `CipherVane/capa_app/logging.py`

**Responsabilidad:** configuración centralizada de logs.

### Documentación y código

-   Logging API: https://docs.python.org/3/library/logging.html
-   Logging HOWTO: https://docs.python.org/3/howto/logging.html
-   Logging Cookbook:
    https://docs.python.org/3/howto/logging-cookbook.html
-   CPython logging:
    https://github.com/python/cpython/blob/main/Lib/logging/**init**.py

### Patrones

``` python
logging.getLogger(...)
logging.basicConfig(...)
logger.debug(...)
logger.info(...)
logger.warning(...)
logger.error(...)
logger.exception(...)
```

### Ejemplo genérico

``` python
import logging

logger = logging.getLogger("example")

def connect():
    logger.info("Iniciando conexión")
    try:
        raise OSError("fallo de ejemplo")
    except OSError:
        logger.exception("No se pudo completar la conexión")
        raise
```

**Comparar:** niveles, formato, handlers, propagación, configuración
única y mensajes que no filtren información sensible.

Nunca registrar claves privadas, secretos compartidos ECDH, contraseñas,
tokens ni material de sesión.

------------------------------------------------------------------------

# 4. Estándares y RFC por archivo

  ----------------------------------------------------------------------------
  Estándar                                 Aplicación
  ---------------------------------------- -----------------------------------
  RFC 5280 ---                             X.509, PKI y validación
  https://www.rfc-editor.org/rfc/rfc5280

  RFC 8446 ---                             TLS 1.3
  https://www.rfc-editor.org/rfc/rfc8446

  RFC 5869 ---                             HKDF
  https://www.rfc-editor.org/rfc/rfc5869

  RFC 6979 ---                             Nonces deterministas ECDSA
  https://www.rfc-editor.org/rfc/rfc6979

  RFC 2986 ---                             PKCS #10
  https://www.rfc-editor.org/rfc/rfc2986

  Noise ---                                Framework de handshakes Noise
  https://noiseprotocol.org/noise.html
  ----------------------------------------------------------------------------

Los RFC describen protocolos y requisitos; no son tutoriales de una
biblioteca Python. Consúltalos junto con la documentación de la API
utilizada.

------------------------------------------------------------------------

# 5. Testing por archivo

## Herramientas

  ------------------------------------------------------------------------------------------------------
  Herramienta             Uso                     Documentación
  ----------------------- ----------------------- ------------------------------------------------------
  pytest                  Pruebas automatizadas   https://docs.pytest.org/

  unittest                Pruebas estándar        https://docs.python.org/3/library/unittest.html

  unittest.mock           Sustitución de          https://docs.python.org/3/library/unittest.mock.html
                          dependencias

  Coverage.py             Cobertura               https://coverage.readthedocs.io/

  Hypothesis              Pruebas basadas en      https://hypothesis.readthedocs.io/
                          propiedades
  ------------------------------------------------------------------------------------------------------

## Matriz de pruebas

  -----------------------------------------------------------------------
  Archivo                             Casos que conviene estudiar
  ----------------------------------- -----------------------------------
  `crypto.py`                         Generación, serialización, carga y
                                      PEM inválido

  `vert_crypt.py`                     Firma válida, inválida y mensaje
                                      alterado

  `exchange.py`                       Secreto compartido coincidente y
                                      derivación HKDF

  `certs.py`                          Certificados, extensiones, fechas y
                                      restricciones

  `estates.py`                        Cadena confiable, inválida y
                                      hostname incorrecto

  `tls_context.py`                    Configuración y rechazo de
                                      certificados no confiables

  `socket_srv.py`                     Aceptación, cierre y errores de
                                      conexión

  `socket_cli.py`                     Conexión, hostname y errores TLS

  `relay.py`                          Datos en ambas direcciones, EOF y
                                      desconexiones

  `exceptions.py`                     Tipo de excepción y propagación

  `logging.py`                        Nivel, mensaje y registro de
                                      excepciones
  -----------------------------------------------------------------------

## Ejemplo genérico de pytest

``` python
def sumar(a, b):
    return a + b


def test_sumar_dos_enteros():
    assert sumar(2, 3) == 5
```

## Ejemplo genérico de mock

``` python
from unittest.mock import Mock


def consultar_servicio(cliente):
    return cliente.get()


def test_consultar_servicio():
    cliente = Mock()
    cliente.get.return_value = {"status": "ok"}

    resultado = consultar_servicio(cliente)

    assert resultado == {"status": "ok"}
    cliente.get.assert_called_once()
```

## Ejemplo genérico de captura de logs

``` python
import logging


def procesar():
    logging.getLogger("example").warning("Operación incompleta")


def test_mensaje_warning(caplog):
    with caplog.at_level(logging.WARNING, logger="example"):
        procesar()

    assert "Operación incompleta" in caplog.text
```

Documentación: https://docs.pytest.org/en/stable/how-to/logging.html

## TDD y DDD: distinción

-   **TDD:** ciclo de escribir una prueba que falla, implementar el
    comportamiento mínimo y reorganizar cuando corresponda.
-   **DDD:** enfoque para modelar el dominio, su lenguaje y sus reglas.
-   **Unit Testing:** prueba de una unidad de comportamiento.
-   **Integration Testing:** prueba de interacción entre componentes.
-   **Mock Testing:** uso de dobles de prueba para aislar dependencias.

TDD y DDD no son tipos de tests. Son conceptos distintos y no deben
imponerse automáticamente.

------------------------------------------------------------------------

# 6. Análisis estático y calidad de Python

  --------------------------------------------------------------------------------------
  Herramienta             Función                 Documentación
  ----------------------- ----------------------- --------------------------------------
  Pyright                 Análisis estático y     https://microsoft.github.io/pyright/
                          tipos

  Mypy                    Comprobación de tipos   https://mypy.readthedocs.io/

  Pylint                  Errores y convenciones  https://pylint.readthedocs.io/

  Ruff                    Linting y reglas        https://docs.astral.sh/ruff/

  Bandit                  Hallazgos de seguridad  https://bandit.readthedocs.io/
                          Python
  --------------------------------------------------------------------------------------

### Ejemplos genéricos de ejecución

``` bash
python -m compileall -q CipherVane/
pyright CipherVane/
mypy CipherVane/
pylint CipherVane/
ruff check CipherVane/
bandit -r CipherVane/
```

Los comandos son ejemplos. Configuración, directorios y versiones deben
ajustarse al proyecto. Un diagnóstico estático es un hallazgo que debe
evaluarse, no una autorización para cambiar código.

------------------------------------------------------------------------

# 7. README y documentación del proyecto

## Referencias

-   README noiseprotocol:
    https://github.com/plizonczyk/noiseprotocol/blob/master/README.md
-   README python-mtls:
    https://github.com/jaemsz/python-mtls/blob/main/README.md
-   PyCA Cryptography: https://github.com/pyca/cryptography
-   MkDocs: https://www.mkdocs.org/
-   Sphinx: https://www.sphinx-doc.org/

## Estructura genérica de README

``` markdown
# Nombre del proyecto

Descripción breve del proyecto y su objetivo.

## Características

- Característica existente 1.
- Característica existente 2.

## Requisitos

- Versión de Python.
- Dependencias.

## Instalación

Instrucciones verificadas de instalación.

## Configuración

Variables y archivos de configuración existentes.

## Estructura

Descripción de los módulos reales.

## Uso

Ejemplos que correspondan al comportamiento implementado.

## Pruebas

Comandos reales para ejecutar los tests.

## Limitaciones

Limitaciones conocidas y verificadas.

## Referencias

Documentación oficial, RFC y proyectos consultados.
```

No documentar funcionalidades futuras como si ya estuvieran
implementadas.

------------------------------------------------------------------------

# 8. Índice definitivo por archivo

  -----------------------------------------------------------------------
  Archivo                 Proyecto de referencia  Documentación principal
  ----------------------- ----------------------- -----------------------
  `crypto.py`             PyCA Cryptography       ECC y Serialization

  `vert_crypt.py`         PyCA Cryptography       ECDSA y Hashes

  `exchange.py`           noiseprotocol + PyCA    ECDH y HKDF

  `certs.py`              python-mtls + PyCA      X.509

  `estates.py`            PyCA                    X.509 Verification

  `tls_context.py`        CPython                 SSLContext

  `socket_srv.py`         CPython + python-mtls   Socket y SSL

  `socket_cli.py`         CPython                 Socket y SSL

  `relay.py`              asyncio-https-proxy +   select, selectors y
                          CPython                 asyncio

  `exceptions.py`         Python                  Exceptions

  `logging.py`            CPython                 Logging
  -----------------------------------------------------------------------

## Orden de consulta recomendado

1.  PyCA Cryptography: estudiar la capa criptográfica.
2.  python-mtls: contrastar certificados y mTLS.
3.  noiseprotocol: estudiar intercambio criptográfico y estados.
4.  CPython: consultar sockets, SSL y logging.
5.  asyncio-https-proxy: estudiar transporte y conexiones asíncronas.
6.  pytest y tests de PyCA: estudiar validación automatizada.

------------------------------------------------------------------------

# 9. Reglas de uso para GPT Codex

Cuando se investigue un archivo de CipherVane, GPT Codex debe:

1.  Identificar el archivo y su responsabilidad actual.
2.  Identificar las funciones y librerías realmente utilizadas.
3.  Consultar primero la documentación oficial de esas APIs.
4.  Localizar el patrón concreto en los repositorios de referencia.
5.  Indicar la ruta del archivo o sección donde aparece el patrón.
6.  Explicar qué hace el patrón y qué diferencias tiene respecto al
    proyecto.
7.  Añadir estándares RFC cuando sean relevantes.
8.  Proporcionar ejemplos genéricos aislados.
9.  Separar errores comprobados, hipótesis y opiniones.
10. Citar las fuentes utilizadas.

### Restricciones

-   No cambiar la lógica del proyecto.
-   No imponer una arquitectura.
-   No introducir dependencias sin solicitud.
-   No realizar refactorizaciones no solicitadas.
-   No entregar una reimplementación completa cuando solo se pide
    investigar.
-   No inventar rutas, funciones, archivos ni características de
    repositorios.
-   No tratar ejemplos educativos como implementaciones listas para
    producción.

**Criterio final:** la documentación y los repositorios sirven para
comprender y contrastar el código existente. Las decisiones de
implementación siguen correspondiendo al desarrollador.
