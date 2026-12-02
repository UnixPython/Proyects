"""Generación y exportación de certificados X.509 — jerarquía PKI con ECC."""
import datetime
import logging
from ipaddress import ip_address
from logger import base
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509 import DNSName, IPAddress
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from cryptography.x509.verification import PolicyBuilder, Store

logger = logging.getLogger(__name__)


# snippet 4.1
@base
def build_ca_root():
    """Construye la CA raíz autofirmada con ECC."""
    clave_ca = ec.generate_private_key(ec.SECP256R1())

    subject_ca = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "Mi CA Raiz"),
    ])

    cert_ca = (
        x509.CertificateBuilder()
        .subject_name(subject_ca)
        .issuer_name(subject_ca)
        .public_key(clave_ca.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
        .not_valid_after(
            datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=3650)
        )
        .add_extension(
            x509.BasicConstraints(ca=True, path_length=None),
            critical=True,
        )
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(clave_ca.public_key()),
            critical=False,
        )
        .sign(clave_ca, hashes.SHA256())
    )
    return cert_ca, clave_ca

# snippet 4.2
@base
def build_ca_intermedia(cert_ca, clave_ca):
    """Construye la CA intermedia firmada por la CA raíz."""
    clave_ca_int = ec.generate_private_key(ec.SECP256R1())

    subject_int =  x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "exhange"),
    ])

    cert_ca_int = (
        x509.CertificateBuilder()
        .subject_name(subject_int)
        .issuer_name(cert_ca.subject)
        .public_key(clave_ca_int.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
        .not_valid_after(
            datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1825)
        )
        .add_extension(
            x509.BasicConstraints(ca=True, path_length=0),
            critical=True,
        )
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(clave_ca_int.public_key()),
            critical=False,
        )
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_subject_key_identifier(
                cert_ca.extensions.get_extension_for_class(
                    x509.SubjectKeyIdentifier
                ).value
            ),
            critical=False,
        )
        .sign(clave_ca, hashes.SHA256())
    )
    return cert_ca_int, clave_ca_int


# snippet 4.3
@base
def build_cert_servidor(cert_int, clave_int):
    """Construye el certificado leaf de servidor firmado por la CA intermedia."""
    clave_servidor = ec.generate_private_key(ec.SECP256R1())

    subject_srv = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "servidor"),
    ])

    cert_servidor = (
        x509.CertificateBuilder()
        .subject_name(subject_srv)
        .issuer_name(cert_int.subject)
        .public_key(clave_servidor.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
        .not_valid_after(
            datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=365)
        )
        .add_extension(
            x509.BasicConstraints(ca=False, path_length=None),
            critical=True,
        )
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=True,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]),
            critical=False,
        )
        .add_extension(
            x509.SubjectAlternativeName([
                DNSName("localhost"),
                IPAddress(ip_address("127.0.0.1")),
            ]),
            critical=False,
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(clave_servidor.public_key()),
            critical=False,
        )
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_subject_key_identifier(
                cert_int.extensions.get_extension_for_class(
                    x509.SubjectKeyIdentifier
                ).value
            ),
            critical=False,
        )
        .sign(clave_int, hashes.SHA256())
    )
    return cert_servidor, clave_servidor


# snippet 4.4
@base
def build_cert_cliente(cert_int, clave_int):
    """Construye el certificado leaf de cliente firmado por la CA intermedia."""
    clave_cliente = ec.generate_private_key(ec.SECP256R1())

    subject_cli = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "cliente"),
    ])

    cert_cliente = (
        x509.CertificateBuilder()
        .subject_name(subject_cli)
        .issuer_name(cert_int.subject)
        .public_key(clave_cliente.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
        .not_valid_after(
            datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=365)
        )
        .add_extension(
            x509.BasicConstraints(ca=False, path_length=None),
            critical=True,
        )
        .add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.CLIENT_AUTH]),
            critical=False,
        )
        .add_extension(
            x509.SubjectAlternativeName([DNSName("cliente")]),
            critical=False,
        )
        .add_extension(
            x509.SubjectKeyIdentifier.from_public_key(clave_cliente.public_key()),
            critical=False,
        )
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_subject_key_identifier(
                cert_int.extensions.get_extension_for_class(
                    x509.SubjectKeyIdentifier
                ).value
            ),
            critical=False,
        )
        .sign(clave_int, hashes.SHA256())
    )
    return cert_cliente, clave_cliente


# ─────────────────────────────────────────────────────────────────────────────
# PERSISTENCIA — ESCRITURA A DISCO
# ─────────────────────────────────────────────────────────────────────────────

# snippet 4.5

@base
def escribir_cert(ruta, cert):
    """Escribe un certificado X.509 en PEM a disco."""
    try:
        with open(ruta, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
    except FileNotFoundError:
        logger.error("La carpeta de destino no existe: %s", ruta)
        raise
    except PermissionError:
        logger.error("Sin permisos de escritura en: %s", ruta)
        raise


@base
def escribir_clave(ruta, clave, password=None):
    """Escribe una clave privada en PEM a disco, con o sin passphrase."""
    algoritmo = (
        serialization.BestAvailableEncryption(password)
        if password else serialization.NoEncryption()
    )
    try:
        with open(ruta, "wb") as f:
            f.write(clave.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=algoritmo,
            ))
    except FileNotFoundError:
        logger.error("La carpeta de destino no existe: %s", ruta)
        raise
    except PermissionError:
        logger.error("Sin permisos de escritura en: %s", ruta)
        raise


@base
def escribir_cadena_ca(ruta, *certs):
    """Escribe la cadena de CA (intermedia + raíz) concatenada en un solo PEM."""
    try:
        with open(ruta, "wb") as f:
            for cert in certs:
                f.write(cert.public_bytes(serialization.Encoding.PEM))
    except FileNotFoundError:
        logger.error("La carpeta de destino no existe: %s", ruta)
        raise
    except PermissionError:
        logger.error("Sin permisos de escritura en: %s", ruta)
        raise

# ─────────────────────────────────────────────────────────────────────────────
# VERIFICACIÓN DE CADENA
# ─────────────────────────────────────────────────────────────────────────────

# snippet 4.6
@base
def verificar_cadena(cert_servidor, cert_ca_int, cert_ca, dns_name):
    """Verifica la cadena X.509 completa contra la CA raíz."""
    store    = Store([cert_ca])
    builder  = PolicyBuilder().store(store)
    verifier = builder.build_server_verifier(DNSName(dns_name))
    return verifier.verify(cert_servidor, [cert_ca_int])


# ─────────────────────────────────────────────────────────────────────────────
# ORQUESTACIÓN PKI
# ─────────────────────────────────────────────────────────────────────────────

@base
def generar_pki():
    """Genera la jerarquía PKI completa y escribe los archivos PEM a disco."""
    cert_ca, clave_ca   = build_ca_root()
    cert_int, clave_int = build_ca_intermedia(cert_ca, clave_ca)
    cert_srv, clave_srv = build_cert_servidor(cert_int, clave_int)
    cert_cli, clave_cli = build_cert_cliente(cert_int, clave_int)

    escribir_cert("ca_root.pem", cert_ca)
    escribir_clave("ca_root_key.pem", clave_ca)
    escribir_cert("ca_int.pem", cert_int)
    escribir_clave("ca_int_key.pem", clave_int)
    escribir_cert("server.pem", cert_srv)
    escribir_clave("server_key.pem", clave_srv)
    escribir_cert("client.pem", cert_cli)
    escribir_clave("client_key.pem", clave_cli)
    escribir_cadena_ca("chain.pem", cert_int, cert_ca)

    verificar_cadena(cert_srv, cert_int, cert_ca, "localhost")
    logger.info("PKI generada y verificada correctamente.")
