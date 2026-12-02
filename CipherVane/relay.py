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
