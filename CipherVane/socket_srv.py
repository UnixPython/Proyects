import socket
import ssl
from tls_context import context, create_context 

def server(ctx, host, port):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, port))
    srv.listen(5)
    raw_conn, addr = srv.accept()
    ssl_conn = ctx.wrap_socket(raw_conn, server_side=True)
    return ssl_conn, addr

def server_client(ctx, host, port):
    raw = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    ssl_conn = ctx.wrap_socket(raw, server_side=False, server_hostname=host)
    ssl_conn.connect((host, port))
    return ssl_conn

def cn_pert(ssl_conn):
    cert = ssl_conn.getpeercert()
    if not cert:
        return None
    subject = dict(x[0] for x in cert["subject"])
    return subject.get("commonName") 

