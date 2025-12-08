from exceptions.exit_exceptions import GracefulExit


def shutdown():
    raise GracefulExit()
