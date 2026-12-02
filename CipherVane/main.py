"""Punto de entrada principal de CipherVane."""
import logging
import os
import sys

from certs import generar_pki
from identity import main as identity_main
from tls_context import context, create_context
from socket_srv import server, server_client, cn_pert
from relay import relay, cerrar

logger = logging.getLogger(__name__)

HOST = "localhost"
PORT = 9443

PEM_SERVIDOR = "server.pem"
PEM_SRV_KEY  = "server_key.pem"
PEM_CLIENTE  = "client.pem"
PEM_CLI_KEY  = "client_key.pem"
PEM_CHAIN    = "chain.pem"
PEM_CA_ROOT  = "ca_root.pem"


def _pems_existen() -> bool:
    """Verifica que los archivos PEM necesarios estén en disco."""
    archivos = [PEM_SERVIDOR, PEM_SRV_KEY, PEM_CLIENTE, PEM_CLI_KEY, PEM_CHAIN, PEM_CA_ROOT]
    faltantes = [a for a in archivos if not os.path.exists(a)]
    if faltantes:
        logger.error("Faltan archivos PEM: %s", faltantes)
        return False
    return True


def run_setup():
    """Configura identidad y genera la PKI completa."""
    identity_main()
    if not _pems_existen():
        logger.info("Generando PKI...")
        generar_pki()
    else:
        logger.info("PKI ya existe en disco, omitiendo generación.")


def run_servidor():
    """Levanta el lado servidor del túnel mTLS."""
    if not _pems_existen():
        raise SystemExit(1)

    ctx_srv = context(PEM_SERVIDOR, PEM_SRV_KEY, PEM_CHAIN)
    logger.info("Servidor escuchando en %s:%s", HOST, PORT)

    ssl_conn, addr = server(ctx_srv, HOST, PORT)
    cn = cn_pert(ssl_conn)
    logger.info("Conexión aceptada desde %s — CN peer: %s", addr, cn)

    try:
        relay(ssl_conn, ssl_conn)
    finally:
        cerrar(ssl_conn)


def run_cliente():
    """Conecta el lado cliente al túnel mTLS."""
    if not _pems_existen():
        raise SystemExit(1)

    ctx_cli = create_context(PEM_CLIENTE, PEM_CLI_KEY, PEM_CA_ROOT)
    logger.info("Cliente conectando a %s:%s", HOST, PORT)

    ssl_conn = server_client(ctx_cli, HOST, PORT)
    cn = cn_pert(ssl_conn)
    logger.info("Conectado — CN servidor: %s", cn)

    try:
        ssl_conn.sendall(b"ping")
        data = ssl_conn.recv(4096)
        logger.info("Respuesta recibida: %s", data)
    finally:
        cerrar(ssl_conn)


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py [setup | servidor | cliente]")
        raise SystemExit(1)

    modo = sys.argv[1].lower()

    if modo == "setup":
        run_setup()
    elif modo == "servidor":
        run_servidor()
    elif modo == "cliente":
        run_cliente()
    else:
        logger.error("Modo desconocido: %s", modo)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
