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
