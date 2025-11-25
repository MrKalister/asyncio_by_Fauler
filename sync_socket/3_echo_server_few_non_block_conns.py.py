import socket
import time

# address type. AF_INET means that we want host_name and port
SOCK_FAMILY = socket.AF_INET
# SOCK_STREAM means that we use TCP(transmission control protocol)
SOCK_TYPE = socket.SOCK_STREAM
SERVER_ADDRESS = ("127.0.0.1", 8000)
BUFFER_SIZE = 2
FINISH_CHARACTERS = b"\r\n"

# create TCP server socket
server_socket = socket.socket(family=SOCK_FAMILY, type=SOCK_TYPE)

# ========== SET SOCKET PARAMS ==========

# socket.SO_REUSEADDR with value 1 helps us reused port
# and avoiding error that address is already used.
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind(SERVER_ADDRESS)

server_socket.listen()
# MAKE socket non-blocking
server_socket.setblocking(False)

connections = []

try:
    while True:
        # as server_socket now is non-blocking
        # code go into this part at once
        # but conn doesn't exist at that moment
        # this solution helps, but it consumes too many resources
        try:
            conn, client_addr = server_socket.accept()
            conn.setblocking(False)
            print(f"Got a request for connect from {client_addr}")
            connections.append(conn)
        except BlockingIOError:
            pass

        for conn in connections:
            buffer = b""

            # receiving data until we receive the final characters
            while buffer[-2:] != FINISH_CHARACTERS:
                data = conn.recv(BUFFER_SIZE)

                if not data:
                    break
                else:
                    print(f"Got a piece of data {data}")
                    buffer += data

                time.sleep(2)

            print(f"All data were got {buffer}")
            conn.send(buffer)

finally:
    server_socket.close()
