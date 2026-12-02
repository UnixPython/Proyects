# **CipherVane — Mapa de repositorios, código fuente y documentación por archivo**

El objetivo es que puedas consultar implementaciones reales de cada componente de CipherVane, localizar el código que te interesa y contrastarlo con la documentación oficial.

Voy a separar tres cosas:

1. **Proyecto de referencia:** repositorio que implementa algo parecido.
2. **Ubicación del código:** archivo o sección concreta que debes estudiar.
3. **Documentación oficial:** especificación de las funciones, clases y protocolos.

No significa que debas copiar esos proyectos ni cambiar tu implementación. Son referencias para estudiar patrones y contrastar tu código actual.

La selección parte de los 11 módulos de tu documento original.&#x20;

referencias_oficiales_proyectos_y_snippets_ciphervane.md



## **1. Repositorios principales**

[What is the Noise Protocol. Introduction to the Noise Protocol… | by Luis Soares | Medium](https://images.openai.com/static-rsc-4/vyp77ehWVR8y5lhIhehARG6XJZE6Z0oJI1ChEZL5ltQQf6J7YCKXNCJBvBsoKHe21ngzNUykK_gWr7h5S4GTXnnSGhWMRCxYN2Nz0zuyiimWW94iqF0M-tooArJZaudxRj3oKhZMzspfjIMgiXwKVmFoEP1aBZ9bk3rYyg7iuAI?purpose=inline)

**1. noiseprotocol**

Prioridad alta

[Repositorio GitHub](https://github.com/plizonczyk/noiseprotocol?utm_source=chatgpt.com)[Documentación](https://noiseprotocol.readthedocs.io/?utm_source=chatgpt.com)

Implementación Python del Noise Protocol Framework.

Estudiar:

- HandshakeState.
- CipherState.
- SymmetricState.
- Intercambio DH.
- Cifrado posterior al handshake.

Es especialmente útil para `exchange.py`, aunque Noise no es equivalente a TLS ni a ECDSA.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

Python 3 implementation · GitHub+1



[A New Proxy Core, Sans I/O](https://images.openai.com/static-rsc-4/82l0R5F7U_33vmZ-MFoqHbG5LqEkCuM3lLq4HgiS7bEpjULClvb4GeMtHgUD-8l3eIjBY9MeyvFiTw7IoQXOrHcpXY3ZfFy3fwvnHjsCQAXwPmv9xUiX9iUDsmrdj16p-pisMVvslwJz5IpzbGRj06AQgedwsxxti1-hydUlS7g?purpose=inline)

**2. asyncio-https-proxy**

Prioridad alta

[Repositorio GitHub](https://github.com/julien-duponchelle/asyncio-https-proxy?utm_source=chatgpt.com)[Documentación](https://asyncio-https-proxy.readthedocs.io/en/latest/?utm_source=chatgpt.com)

Proxy HTTPS asíncrono con generación dinámica de certificados.

Estudiar:

- Gestión de conexiones.
- Contextos TLS.
- Autoridad certificadora.
- Interceptación de tráfico.
- Arquitectura asyncio.

Especialmente útil para `certs.py` y la capa de red. Ten presente que es un proxy de interceptación, no simplemente un relay TCP.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



[HTTPS/TLS Proxy | NetworkAcademy.IO](https://images.openai.com/static-rsc-4/BOJai34Q6WhNnyyWC0zCafVkNM5pOQ5iHL-4lDt2tDPHzR0QFf3NxfnbszydK6OP8LA50rzkUJFJ_2avBD5LrfbexU36UD7lC9frKiQ3ZGaYzVdUer5GKW2Dg5QMx3ZhH9HPQZGgYxHfhUe7QUek_HGA562IpYRSID1Yay903dw?purpose=inline)

**3. python-mtls**

Prioridad alta

[Repositorio GitHub](https://github.com/jaemsz/python-mtls?utm_source=chatgpt.com)

Estudiar directamente:

- [generate_certs.sh](https://github.com/jaemsz/python-mtls/blob/main/generate_certs.sh?utm_source=chatgpt.com)
- [proxy.py](https://github.com/jaemsz/python-mtls/blob/main/proxy.py?utm_source=chatgpt.com)
- [README.md](https://github.com/jaemsz/python-mtls/blob/main/README.md?utm_source=chatgpt.com)

Implementa una cadena Root CA → Intermediate CA → Leaf y un proxy mTLS.

Es una referencia educativa pequeña, no una implementación de seguridad auditada.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub



[GitHub - pyca/cryptography: cryptography is a package designed to expose cryptographic primitives and recipes to Python developers. · GitHub](https://images.openai.com/static-rsc-4/ekw-k7zDnyheobLbhUhxB-RobqPag20exledHgeWRJ60nvUayafdMOfUQmqLMc3A_pVGv547RspxhzIQy2hyMIEVhIL1ag07BmIA3jatOPRmCiGi064hDIBEMtCgQ4YzzDkOEATyRjeNVXE6_Y7Paf84f4jqVa9TwzFGjVfEm58?purpose=inline)

**4. PyCA Cryptography**

Referencia oficial principal

[Repositorio GitHub](https://github.com/pyca/cryptography?utm_source=chatgpt.com)[Documentación oficial](https://cryptography.io/en/latest/?utm_source=chatgpt.com)

Estudiar:

- Implementaciones de primitivas.
- Tests criptográficos.
- API de X.509.
- Serialización.
- Derivación de claves.

Es tu referencia principal para `capa_cripto/`.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



# **2. Referencias exactas por archivo**

## **A.&#x20;**`CipherVane/capa_cripto/`

### **1.&#x20;**`crypto.py`

Referencia principal: PyCA Cryptography

**Qué debes localizar en el código:**

| Elemento             | Patrón que estudiar         |
| -------------------- | --------------------------- |
| Generación ECC       | `ec.generate_private_key()` |
| Clave pública        | `private_key.public_key()`  |
| Clave privada PEM    | `private_bytes()`           |
| Clave pública PEM    | `public_bytes()`            |
| Carga PEM            | `load_pem_private_key()`    |
| Protección de claves | `BestAvailableEncryption()` |

**Documentación y código:**

- [ECC — API y ejemplos](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ec/?utm_source=chatgpt.com)
- [Serialization — API y ejemplos](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/serialization/?utm_source=chatgpt.com)
- [PyCA — Tests de implementación](https://github.com/pyca/cryptography/tree/main/tests?utm_source=chatgpt.com)
- [Noise Protocol — gestión de claves](https://github.com/plizonczyk/noiseprotocol?utm_source=chatgpt.com)

**Qué comparar con CipherVane:** generación de claves P-256, formatos PEM, protección de claves privadas y manejo de excepciones.

### **2.&#x20;**`vert_crypt.py`

Referencia principal: PyCA Cryptography

**Qué debes localizar:**

| Elemento       | Patrón                |
| -------------- | --------------------- |
| Firma ECDSA    | `private_key.sign()`  |
| Verificación   | `public_key.verify()` |
| Hash           | `hashes.SHA256()`     |
| Error de firma | `InvalidSignature`    |

**Páginas concretas:**

- [Elliptic Curve Signatures](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ec/?utm_source=chatgpt.com#elliptic-curve-signatures)
- [Asymmetric Utilities](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/utils/?utm_source=chatgpt.com)
- [Cryptographic Hashes](https://cryptography.io/en/latest/hazmat/primitives/cryptographic-hashes/?utm_source=chatgpt.com)
- [Tests de primitivas criptográficas](https://github.com/pyca/cryptography/tree/main/tests/hazmat/primitives?utm_source=chatgpt.com)

**Qué comparar:** firma, verificación, datos alterados, firmas inválidas y excepciones.

### **3.&#x20;**`exchange.py`

Referencia principal: noiseprotocol

**Qué debes localizar:**

| Elemento               | Patrón                   |
| ---------------------- | ------------------------ |
| Intercambio ECDH       | `private_key.exchange()` |
| Claves efímeras        | Generación de pares DH   |
| HKDF                   | `HKDF(...).derive()`     |
| Estado de handshake    | `HandshakeState`         |
| Derivación de secretos | `SymmetricState`         |

**Código y documentación:**

- [Directorio noise/](https://github.com/plizonczyk/noiseprotocol/tree/master/noise?utm_source=chatgpt.com)
- [state.py](https://github.com/plizonczyk/noiseprotocol/blob/master/noise/state.py?utm_source=chatgpt.com)
- [ECDH](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ec/?utm_source=chatgpt.com#elliptic-curve-key-exchange-algorithm)
- [HKDF](https://cryptography.io/en/latest/hazmat/primitives/key-derivation-functions/?utm_source=chatgpt.com)
- [RFC 5869](https://www.rfc-editor.org/rfc/rfc5869?utm_source=chatgpt.com)
- [Noise Protocol Specification](https://noiseprotocol.org/noise.html?utm_source=chatgpt.com)

**Qué comparar:** intercambio efímero, separación de claves, derivación de secretos y estados del handshake.

### **4.&#x20;**`certs.py`

Referencia principal: python-mtls + PyCA

Este archivo es uno de los más importantes de CipherVane.

**Código concreto:**

- [Generación de certificados — generate_certs.sh](https://github.com/jaemsz/python-mtls/blob/main/generate_certs.sh?utm_source=chatgpt.com)
- [Tutorial de construcción X.509](https://cryptography.io/en/latest/x509/tutorial/?utm_source=chatgpt.com)
- [Código fuente del tutorial oficial](https://github.com/pyca/cryptography/blob/main/docs/x509/tutorial.rst?utm_source=chatgpt.com)
- [X.509 API Reference](https://cryptography.io/en/latest/x509/reference/?utm_source=chatgpt.com)

**Ubicaciones y patrones que debes estudiar:**

| Patrón                   | Función                      |
| ------------------------ | ---------------------------- |
| `CertificateBuilder`     | Construcción de certificados |
| `BasicConstraints`       | CA y restricciones de cadena |
| `KeyUsage`               | Permisos criptográficos      |
| `ExtendedKeyUsage`       | Uso servidor/cliente         |
| `SubjectAlternativeName` | Identidad DNS/IP             |
| `SubjectKeyIdentifier`   | Identificador de clave       |
| `AuthorityKeyIdentifier` | Identificación del emisor    |
| `.sign()`                | Firma del certificado        |

También estudia:

- [RFC 5280 — PKIX](https://www.rfc-editor.org/rfc/rfc5280?utm_source=chatgpt.com)
- [RFC 2986 — PKCS #10](https://www.rfc-editor.org/rfc/rfc2986?utm_source=chatgpt.com)

**Qué comparar:** Root CA, Intermediate CA, certificados Leaf, extensiones, fechas de validez y firma de certificados.

### **5.&#x20;**`estates.py`

Referencia principal: PyCA X.509 Verification

**Código exacto que debes localizar:**

- [verification.rst — implementación oficial de referencia](https://github.com/pyca/cryptography/blob/main/docs/x509/verification.rst?utm_source=chatgpt.com)
- [X.509 Verification](https://cryptography.io/en/latest/x509/verification/?utm_source=chatgpt.com)
- [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280?utm_source=chatgpt.com)

**Patrones:**

```
Store(...)PolicyBuilder()build_server_verifier(...)build_client_verifier(...)verifier.verify(...)
```

Estudia especialmente:

- Trust Store.
- Path Validation.
- Certificate Chain.
- Intermediates.
- Verification Time.
- DNSName e IPAddress.

Una advertencia importante: la documentación de PyCA indica que estas APIs de verificación todavía deben considerarse inestables respecto a su política de compatibilidad. No confundas que estén disponibles con que su interfaz sea definitiva.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://cryptography.io\&sz=32)

Cryptography 51.0.0-dev1 documentation+2



## **B.&#x20;**`CipherVane/capa_red/`

### **6.&#x20;**`tls_context.py`

Referencia principal: Python SSL

**Código fuente y ejemplos:**

- [CPython — ssl.py](https://github.com/python/cpython/blob/main/Lib/ssl.py?utm_source=chatgpt.com)
- [Documentación fuente de SSL](https://github.com/python/cpython/blob/main/Doc/library/ssl.rst?utm_source=chatgpt.com)
- [SSLContext](https://docs.python.org/3/library/ssl.html?utm_source=chatgpt.com#ssl.SSLContext)
- [load_cert_chain()](https://docs.python.org/3/library/ssl.html?utm_source=chatgpt.com#ssl.SSLContext.load_cert_chain)
- [load_verify_locations()](https://docs.python.org/3/library/ssl.html?utm_source=chatgpt.com#ssl.SSLContext.load_verify_locations)
- [RFC 8446 — TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446?utm_source=chatgpt.com)

**Patrones:**

```
ssl.SSLContext(...)ssl.PROTOCOL_TLS_SERVERssl.PROTOCOL_TLS_CLIENTssl.CERT_REQUIREDssl.create_default_context(...)
```

Qué comparar:

- Configuración del cliente.
- Configuración del servidor.
- Certificados de confianza.
- Verificación de identidad.
- Autenticación mutua.

### **7.&#x20;**`socket_srv.py`

Referencia principal: CPython Socket + python-mtls

**Código concreto:**

- [python-mtls — proxy.py](https://github.com/jaemsz/python-mtls/blob/main/proxy.py?utm_source=chatgpt.com)
- [CPython — socket.py](https://github.com/python/cpython/blob/main/Lib/socket.py?utm_source=chatgpt.com)
- [accept()](https://docs.python.org/3/library/socket.html?utm_source=chatgpt.com#socket.socket.accept)
- [bind()](https://docs.python.org/3/library/socket.html?utm_source=chatgpt.com#socket.socket.bind)
- [listen()](https://docs.python.org/3/library/socket.html?utm_source=chatgpt.com#socket.socket.listen)
- [wrap_socket()](https://docs.python.org/3/library/ssl.html?utm_source=chatgpt.com#ssl.SSLContext.wrap_socket)

**Patrones que debes estudiar:**

```
socket.socket()setsockopt()bind()listen()accept()wrap_socket()
```

Qué comparar: creación del servidor, aceptación de conexiones, establecimiento TLS y manejo de errores.

### **8.&#x20;**`socket_cli.py`

Referencia principal: CPython SSL + Socket

**Código concreto:**

- [Ejemplos oficiales SSL](https://github.com/python/cpython/blob/main/Doc/library/ssl.rst?utm_source=chatgpt.com)
- [create_connection()](https://docs.python.org/3/library/socket.html?utm_source=chatgpt.com#socket.create_connection)
- [wrap_socket()](https://docs.python.org/3/library/ssl.html?utm_source=chatgpt.com#ssl.SSLContext.wrap_socket)
- [getpeercert()](https://docs.python.org/3/library/ssl.html?utm_source=chatgpt.com#ssl.SSLSocket.getpeercert)

**Patrones:**

```
socket.create_connection()context.wrap_socket()server_hostname=getpeercert()
```

Qué comparar: conexión TCP, handshake TLS, validación del servidor y autenticación del cliente.

### **9.&#x20;**`relay.py`

Referencia principal: asyncio-https-proxy + CPython

**Código y documentación:**

- [Repositorio asyncio-https-proxy](https://github.com/julien-duponchelle/asyncio-https-proxy?utm_source=chatgpt.com)
- [select](https://docs.python.org/3/library/select.html?utm_source=chatgpt.com)
- [selectors](https://docs.python.org/3/library/selectors.html?utm_source=chatgpt.com)
- [asyncio Streams](https://docs.python.org/3/library/asyncio-stream.html?utm_source=chatgpt.com)
- [asyncio Protocols](https://docs.python.org/3/library/asyncio-protocol.html?utm_source=chatgpt.com)
- [CPython — selectors.py](https://github.com/python/cpython/blob/main/Lib/selectors.py?utm_source=chatgpt.com)

**Patrones:**

```
select.select(...)selectors.DefaultSelector()sock.recv(...)sock.sendall(...)asyncio.open_connection(...)asyncio.start_server(...)
```

Qué comparar:

- Relay bidireccional.
- Multiplexación de conexiones.
- Cierre de sockets.
- EOF.
- Lecturas parciales.
- Backpressure.

No mezcles automáticamente los modelos bloqueante y asíncrono: estudia sus diferencias antes de trasladar un patrón.

## **C.&#x20;**`CipherVane/capa_app/`

### **10.&#x20;**`exceptions.py`

Referencia principal: Python + noiseprotocol

**Código y documentación:**

- [User-defined Exceptions](https://docs.python.org/3/tutorial/errors.html?utm_source=chatgpt.com#user-defined-exceptions)
- [Built-in Exceptions](https://docs.python.org/3/library/exceptions.html?utm_source=chatgpt.com)
- [Noise — implementación de estados y errores](https://github.com/plizonczyk/noiseprotocol/tree/master/noise?utm_source=chatgpt.com)
- [noise/state.py](https://github.com/plizonczyk/noiseprotocol/blob/master/noise/state.py?utm_source=chatgpt.com)

**Patrones:**

```
class CustomError(Exception):    passraise CustomError("...")
```

Estudia jerarquías, excepciones específicas y propagación de errores.

### **11.&#x20;**`logging.py`

Referencia principal: Python Logging

**Código y documentación:**

- [CPython — logging/**init**.py](https://github.com/python/cpython/blob/main/Lib/logging/__init__.py?utm_source=chatgpt.com)
- [Logging API](https://docs.python.org/3/library/logging.html?utm_source=chatgpt.com)
- [Logging HOWTO](https://docs.python.org/3/howto/logging.html?utm_source=chatgpt.com)
- [Logging Cookbook](https://docs.python.org/3/howto/logging-cookbook.html?utm_source=chatgpt.com)

**Patrones:**

```
logging.getLogger(...)logging.basicConfig(...)logger.debug(...)logger.info(...)logger.warning(...)logger.error(...)logger.exception(...)
```

Qué comparar:

- Configuración centralizada.
- Niveles de logging.
- Excepciones.
- Formatos.
- Handlers.
- Registro de eventos de red.

No registrar claves privadas, secretos ECDH, contraseñas ni contenido sensible.

# **3. Referencias para pruebas de CipherVane**

No necesitas incorporar un framework de testing por cada archivo. Estas referencias cubren los módulos actuales.

| Archivo          | Qué probar                                       | Referencia                                                                                        |
| ---------------- | ------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| `crypto.py`      | Generación, carga y serialización de claves      | [pytest](https://docs.pytest.org/en/stable/?utm_source=chatgpt.com)                               |
| `vert_crypt.py`  | Firma válida, firma inválida y datos modificados | [PyCA](https://cryptography.io/en/latest/?utm_source=chatgpt.com)                                 |
| `exchange.py`    | Secretos compartidos y derivación HKDF           | [noiseprotocol](https://github.com/plizonczyk/noiseprotocol?utm_source=chatgpt.com)               |
| `certs.py`       | Certificados, extensiones y vencimiento          | [PyCA tests](https://github.com/pyca/cryptography/tree/main/tests?utm_source=chatgpt.com)         |
| `estates.py`     | Cadenas válidas e inválidas                      | [X.509 Verification](https://cryptography.io/en/latest/x509/verification/?utm_source=chatgpt.com) |
| `tls_context.py` | Configuración y rechazo de certificados          | [SSL](https://docs.python.org/3/library/ssl.html?utm_source=chatgpt.com)                          |
| `socket_srv.py`  | Aceptación y cierre de conexiones                | [Mock](https://docs.python.org/3/library/unittest.mock.html?utm_source=chatgpt.com)               |
| `socket_cli.py`  | Conexión y errores TLS                           | [pytest](https://docs.pytest.org/en/stable/?utm_source=chatgpt.com)                               |
| `relay.py`       | Transmisión bidireccional y desconexiones        | [asyncio](https://docs.python.org/3/library/asyncio.html?utm_source=chatgpt.com)                  |
| `exceptions.py`  | Jerarquía y propagación                          | [unittest](https://docs.python.org/3/library/unittest.html?utm_source=chatgpt.com)                |
| `logging.py`     | Mensajes y niveles de registro                   | [pytest logging](https://docs.pytest.org/en/stable/how-to/logging.html?utm_source=chatgpt.com)    |

**Repositorio que debes examinar para estudiar tests reales:**

- [noiseprotocol](https://github.com/plizonczyk/noiseprotocol/tree/master?utm_source=chatgpt.com): incluye pruebas ejecutables con pytest.
- [PyCA Cryptography Tests](https://github.com/pyca/cryptography/tree/main/tests?utm_source=chatgpt.com): pruebas de primitivas y comportamientos criptográficos.
- [asyncio-https-proxy](https://github.com/julien-duponchelle/asyncio-https-proxy?utm_source=chatgpt.com): referencia de pruebas y comportamiento de un proxy asíncrono.

# **4. README y documentación del proyecto**

Para estudiar cómo documentar CipherVane, utilizaría estas referencias:

| Proyecto                                                                                                         | Qué estudiar                            |
| ---------------------------------------------------------------------------------------------------------------- | --------------------------------------- |
| [noiseprotocol README](https://github.com/plizonczyk/noiseprotocol/blob/master/README.md?utm_source=chatgpt.com) | Instalación, ejemplos y dependencias    |
| [python-mtls README](https://github.com/jaemsz/python-mtls/blob/main/README.md?utm_source=chatgpt.com)           | Arquitectura y funcionamiento mTLS      |
| [PyCA Cryptography](https://github.com/pyca/cryptography?utm_source=chatgpt.com)                                 | Documentación técnica de una biblioteca |
| [MkDocs](https://www.mkdocs.org/?utm_source=chatgpt.com)                                                         | Documentación técnica navegable         |
| [Sphinx](https://www.sphinx-doc.org/?utm_source=chatgpt.com)                                                     | Documentación de módulos y API          |

No necesitas Sphinx ni MkDocs obligatoriamente. Un README bien documentado es suficiente para empezar.

# **5. Estándares que corresponden a cada módulo**

Estos son los documentos normativos que debes tener localizados:

| Estándar                                                                           | Módulo                    |
| ---------------------------------------------------------------------------------- | ------------------------- |
| [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280?utm_source=chatgpt.com)          | `certs.py`, `estates.py`  |
| [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446?utm_source=chatgpt.com)          | `tls_context.py`, sockets |
| [RFC 5869](https://www.rfc-editor.org/rfc/rfc5869?utm_source=chatgpt.com)          | `exchange.py`             |
| [RFC 6979](https://www.rfc-editor.org/rfc/rfc6979?utm_source=chatgpt.com)          | `vert_crypt.py`           |
| [Noise Specification](https://noiseprotocol.org/noise.html?utm_source=chatgpt.com) | `exchange.py`             |

# **6. Índice definitivo de estudio**

Esta es la lista que conservaría como referencia de investigación de CipherVane.

| Archivo          | Proyecto principal  | Documentación principal |
| ---------------- | ------------------- | ----------------------- |
| `crypto.py`      | PyCA                | ECC y Serialization     |
| `vert_crypt.py`  | PyCA                | ECDSA                   |
| `exchange.py`    | noiseprotocol       | ECDH y HKDF             |
| `certs.py`       | python-mtls         | X.509                   |
| `estates.py`     | PyCA                | Verification            |
| `tls_context.py` | CPython             | SSL                     |
| `socket_srv.py`  | python-mtls         | Socket y SSL            |
| `socket_cli.py`  | CPython             | Socket y SSL            |
| `relay.py`       | asyncio-https-proxy | asyncio y select        |
| `exceptions.py`  | noiseprotocol       | Exceptions              |
| `logging.py`     | CPython             | Logging                 |

**Orden recomendado de consulta**

1. PyCA Cryptography: estudia toda la capa criptográfica.
2. python-mtls: contrasta la jerarquía de certificados y mTLS.
3. noiseprotocol: estudia intercambio criptográfico y estados.
4. CPython: consulta las implementaciones oficiales de sockets, SSL y logging.
5. asyncio-https-proxy: estudia transporte y conexiones asíncronas.
6. pytest y PyCA Tests: consulta pruebas reales de cada comportamiento.

**Dos advertencias sobre las referencias:**

- `noiseprotocol` implementa un protocolo criptográfico diferente de TLS. No debes asumir que sus mecanismos se pueden intercambiar directamente con mTLS.
- `python-mtls` es un proyecto educativo pequeño. Es útil para observar una implementación, pero no debes tratarlo como autoridad de seguridad.

También evitaría tomar `wstunnel` como referencia de implementación Python sin verificar el repositorio y su lenguaje: el proyecto conocido con ese nombre no debe confundirse con una biblioteca Python.

**Mi recomendación para GPT Codex:** conserva esta tabla como índice de investigación. Cuando abras un archivo, GPT Codex debería buscar primero la documentación de las funciones utilizadas, después localizar implementaciones reales en los repositorios indicados y finalmente contrastar el comportamiento con los estándares correspondientes. No debe modificar el archivo ni proponer cambios de arquitectura como consecuencia de esa investigación.
