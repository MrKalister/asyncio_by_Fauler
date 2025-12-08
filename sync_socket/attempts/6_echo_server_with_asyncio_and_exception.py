import asyncio
import logging
from asyncio import AbstractEventLoop
from socket import socket, AF_INET, SOCK_STREAM, SOL_SOCKET, SO_REUSEADDR


logger = logging.getLogger(__name__)

# address type. AF_INET means that we want host_name and port
SOCK_FAMILY = AF_INET
# SOCK_STREAM means that we use TCP(transmission control protocol)
SOCK_TYPE = SOCK_STREAM
SERVER_ADDRESS = ("127.0.0.1", 8000)
BUFFER_SIZE = 1024


async def echo(
    sock: socket,
    loop: AbstractEventLoop,
):
    # Asyncio will kill every task when the app stops.
    # When it happens asyncio raise CanceledError
    # for each working task in row where await is as a sign to stop.
    # So bypassing it we correctly close the socket in finally part.
    try:
        while data := await loop.sock_recv(sock, BUFFER_SIZE):
            print(f"Got data {data}")
            if data == b"boom\r\n":
                raise Exception("Unexpected error")
            await loop.sock_sendall(sock=sock, data=data)
    except Exception as e:
        logger.exception(e)
    # except asyncio.CancelledError:
    #     print("We have got cancel error")
    #     raise
    finally:
        sock.close()


async def listen_for_connections(
    sock: socket,
    loop: AbstractEventLoop,
):
    # Listening port we can manage only one connection.
    # So that's why we use coroutine instead of task.
    while True:
        connection, address = await loop.sock_accept(sock)
        connection.setblocking(False)
        print(f"Got a request for connect from {address}")
        # We can have several connections.
        # And as we would like to serve each one
        # we should create task.
        asyncio.create_task(echo(sock=connection, loop=loop))


async def main():
    # create TCP server socket
    server_socket = socket(family=SOCK_FAMILY, type=SOCK_TYPE)
    server_socket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
    server_socket.bind(SERVER_ADDRESS)
    # make socket non-blocking
    server_socket.setblocking(False)

    server_socket.listen()

    await listen_for_connections(sock=server_socket, loop=asyncio.get_event_loop())


if __name__ == "__main__":
    asyncio.run(main())
