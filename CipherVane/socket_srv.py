"""Abstracción de conexión de red TLS para cliente y servidor."""

import socket
import ssl

def server(ctx: ssl.SSLContext, host: str, port: int) -> tuple[ssl.SSLSocket, tuple[str, int]]:
    """Crea servidor TLS, acepta una conexión y la retorna ya envuelta."""
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, port))
    srv.listen(5)
    raw_conn, addr = srv.accept()
    ssl_conn = ctx.wrap_socket(raw_conn, server_side=True)
    return ssl_conn, addr

def server_client(ctx: ssl.SSLContext, host: str, port: int) -> ssl.SSLSocket:
    """Crea cliente TLS y se conecta al servidor."""
    raw = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    ssl_conn = ctx.wrap_socket(raw, server_side=False, server_hostname=host)
    ssl_conn.connect((host, port))
    return ssl_conn

def cn_pert(ssl_conn: ssl.SSLSocket) -> str | None:
    """Obtiene el Common Name del certificado del peer."""
    cert = ssl_conn.getpeercert()
    if not cert:
        return None
    for rdn in cert.get("subject", []):
        for key, value in rdn:
            if key == "commonName":
                return value
    return None
