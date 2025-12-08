# Now we use selectors to let OS observes for sockets.
# It let us do not overuse processor.
# In this case OS will give us events from sockets
# when this specific event happens in socket or when timeout is done.

import selectors
from selectors import SelectorKey
import socket
from typing import List, Tuple

# address type. AF_INET means that we want host_name and port
SOCK_FAMILY = socket.AF_INET
# SOCK_STREAM means that we use TCP(transmission control protocol)
SOCK_TYPE = socket.SOCK_STREAM
SERVER_ADDRESS = ("127.0.0.1", 8000)
BUFFER_SIZE = 2
FINISH_CHARACTERS = b"\r\n"
TIMEOUT = 1

# create TCP server socket
server_socket = socket.socket(family=SOCK_FAMILY, type=SOCK_TYPE)

# ========== SET SOCKET PARAMS ==========

# socket.SO_REUSEADDR with value 1 helps us reused port
# and avoiding error that address is already used.
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind(SERVER_ADDRESS)
# make socket non-blocking
server_socket.setblocking(False)

# create selector
selector = selectors.DefaultSelector()
# register server socket
selector.register(server_socket, selectors.EVENT_READ)

server_socket.listen()


while True:
    events: List[Tuple[SelectorKey, int]] = selector.select(timeout=TIMEOUT)

    if not events:
        print("Timeout is done, there are not events. Wait again")

    for event, _ in events:
        event_socket = event.fileobj

        if event_socket == server_socket:
            conn, client_addr = server_socket.accept()
            conn.setblocking(False)
            print(f"Got a request for connect from {client_addr}")
            selector.register(conn, selectors.EVENT_READ)
        else:
            data = event_socket.recv(1024)
            print(f"All data were got {data}")
            event_socket.send(data)
