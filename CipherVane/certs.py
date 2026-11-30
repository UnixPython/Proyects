"""Generación y exportación de certificados X.509 — jerarquía PKI con ECC."""
import datetime
import logging
from ipaddress import ip_address

from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509 import DNSName, IPAddress
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

logger = logging.getLogger(__name__)


# snippet 4.1
def build_ca_root(_key_cert):
    """Construye la CA raíz autofirmada con ECC."""
    key_cert = ec.generate_private_key(ec.SECP256R1())
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, 'Root CA'),
    ])
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key_cert.public_key())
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
            x509.SubjectKeyIdentifier.from_public_key(key_cert.public_key()),
            critical=False,
        )
        .sign(key_cert, hashes.SHA256())
    )
    return cert


# snippet 4.2
def build_ca_intermedia(_key_int, cert_ca, _ke_yca):
    """Construye la CA intermedia firmada por la CA raíz."""
    key_int = ec.generate_private_key(ec.SECP256R1())

    ke_yka = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "exchange"),
    ])

    cert_ca = (
        x509.CertificateBuilder()
        .subject_name(ke_yka)
        .issuer_name(cert_ca.subject)
        .public_key(cert_ca.public_key())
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
            x509.AuthorityKeyIdentifier.from_issuer_subject_key_identifier(
                cert_ca.extensions.get_extension_for_class(
                    x509.SubjectKeyIdentifier
                ).value
            ),
            critical=False,
        )
        .sign(key_int, hashes.SHA256())
    )
    return cert_ca


# snippet 4.3
def build_cert_servidor(_key_int, cert_ca, _ke_yca):
    """Construye el certificado leaf de servidor firmado por la CA intermedia."""
    key_int = ec.generate_private_key(ec.SECP256R1())
    ke_yca = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, "server"),
    ])

    cert_ca = (
        x509.CertificateBuilder()
        .subject_name(ke_yca)
        .issuer_name(cert_ca.subject)
        .public_key(key_int.public_key())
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
            x509.SubjectKeyIdentifier.from_public_key(key_int.public_key()),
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
        .sign(key_int, hashes.SHA256())
    )
    return cert_ca


# snippet 4.4
def build_cert_cliente(clave_cliente, cert_ca_int, clave_ca_int):
    """Construye el certificado leaf de cliente firmado por la CA intermedia."""
    ...


# ─────────────────────────────────────────────────────────────────────────────
# PERSISTENCIA — ESCRITURA A DISCO
# ─────────────────────────────────────────────────────────────────────────────

# snippet 4.5
def escribir_cert(ruta, cert):
    """Escribe un certificado X.509 en PEM a disco."""
    ...

def escribir_clave(ruta, clave, password=None):
    """Escribe una clave privada en PEM a disco, con o sin passphrase."""
    ...

def escribir_cadena_ca(ruta, *certs):
    """Escribe la cadena de CA (intermedia + raíz) concatenada en un solo PEM."""
    ...


# ─────────────────────────────────────────────────────────────────────────────
# VERIFICACIÓN DE CADENA
# ─────────────────────────────────────────────────────────────────────────────

# snippet 4.6
def verificar_cadena(cert_servidor, cert_ca_int, cert_ca, dns_name):
    """Verifica la cadena X.509 completa contra la CA raíz."""
    ...
