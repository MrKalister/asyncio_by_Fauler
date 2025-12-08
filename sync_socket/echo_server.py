import asyncio
import logging
import signal
from asyncio import AbstractEventLoop
from socket import socket, AF_INET, SOCK_STREAM, SOL_SOCKET, SO_REUSEADDR
from typing import List

from exceptions.exit_exceptions import GracefulExit
from util.shutdown import shutdown

logger = logging.getLogger(__name__)

# address type. AF_INET means that we want host_name and port
SOCK_FAMILY = AF_INET
# SOCK_STREAM means that we use TCP(transmission control protocol)
SOCK_TYPE = SOCK_STREAM
SERVER_ADDRESS = ("127.0.0.1", 8000)
BUFFER_SIZE = 1024
CANCEL_WAIT = 5


async def echo(
    sock: socket,
    loop: AbstractEventLoop,
) -> None:
    # Asyncio will kill every task when the app stops.
    # When it happens asyncio raise CanceledError
    # for each working task in row where await is as a sign to stop.
    # So bypassing it we correctly close the socket in finally part.
    try:
        while data := await loop.sock_recv(sock, BUFFER_SIZE):
            logger.debug("Got data %r", data)
            # debug only
            # if data == b"boom\r\n":
            #     raise Exception("Unexpected error")
            await loop.sock_sendall(sock=sock, data=data)
    except Exception as e:
        logger.exception(e)
    finally:
        sock.close()


echo_tasks = []


async def listen_for_connections(
    sock: socket,
    loop: AbstractEventLoop,
):
    """Creates Task for each connection."""

    # Listening port we can manage only one connection.
    # So that's why we use coroutine instead of task.
    while True:
        connection, address = await loop.sock_accept(sock)
        connection.setblocking(False)
        logger.info("Got a request for connect from %r", address)
        # We can have several connections.
        # And as we would like to serve each one
        # we should create task.
        echo_task = asyncio.create_task(echo(sock=connection, loop=loop))
        echo_tasks.append(echo_task)


async def close_echo_tasks(echo_tasks: List[asyncio.Task]):
    """Closes tasks giving time to close."""

    waiters = [asyncio.wait_for(task, CANCEL_WAIT) for task in echo_tasks]

    for task in waiters:
        try:
            await task
        except asyncio.exceptions.TimeoutError:
            logger.exception("Timeout for cancel is over.")


async def get_server_socket() -> socket:
    """Creates server socket."""

    # create TCP server socket
    server_socket = socket(family=SOCK_FAMILY, type=SOCK_TYPE)
    server_socket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)

    server_socket.bind(SERVER_ADDRESS)
    # make socket non-blocking
    server_socket.setblocking(False)

    return server_socket


async def main():

    server_socket = await get_server_socket()
    server_socket.listen()

    for signame in {"SIGINT", "SIGTERM"}:
        loop.add_signal_handler(getattr(signal, signame), shutdown)

    await listen_for_connections(sock=server_socket, loop=loop)


if __name__ == "__main__":
    loop = asyncio.new_event_loop()

    try:
        loop.run_until_complete(main())
    except GracefulExit:
        loop.run_until_complete(close_echo_tasks(echo_tasks))
    finally:
        loop.close()
