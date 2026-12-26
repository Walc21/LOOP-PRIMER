#!/usr/bin/env python3
"""Run a command in a network namespace whose only way out is the gateway (ADR-062).

Usage: amkl_gateway_isolation.py [--host-port PORT] -- COMMAND [ARG...]

The command sees a loopback interface and nothing else. 127.0.0.1:20128 inside it
is relayed through a private Unix socket to a loopback port on the host. External
traffic is made by the gateway, not by the command. Only the network is isolated:
the file system, and Unix sockets reachable through it, are unchanged.
No host network setting is touched and no privilege is required.
"""
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading

GATEWAY = ("127.0.0.1", 20128)
_INNER = "--inner"
_INNER_BWRAP = "--inner-bwrap"


def _pipe(source, sink):
    try:
        while data := source.recv(65536):
            sink.sendall(data)
    except OSError:
        pass
    finally:
        try:
            sink.shutdown(socket.SHUT_WR)
        except OSError:
            pass


def _relay(server, family, address):
    def serve(client):
        with client, socket.socket(family) as upstream:
            try:
                upstream.connect(address)
            except OSError:
                return
            back = threading.Thread(target=_pipe, args=(upstream, client), daemon=True)
            back.start()
            _pipe(client, upstream)
            back.join()

    def accept():
        while True:
            try:
                client, _ = server.accept()
            except OSError:
                return
            threading.Thread(target=serve, args=(client,), daemon=True).start()

    threading.Thread(target=accept, daemon=True).start()


def _inside(path, command):
    subprocess.run(["ip", "link", "set", "lo", "up"], check=True)
    with socket.create_server(GATEWAY) as server:
        _relay(server, socket.AF_UNIX, path)
        # The command keeps no capability over the namespace.
        return subprocess.call([
            "setpriv", "--no-new-privs", "--bounding-set=-all", "--ambient-caps=-all",
            "--inh-caps=-all", *command,
        ])


def _inside_bwrap(path, command):
    with socket.create_server(GATEWAY) as server:
        _relay(server, socket.AF_UNIX, path)
        return subprocess.call(command)


def _unshare_supported():
    try:
        result = subprocess.run(
            ["unshare", "--user", "--map-current-user", "--keep-caps", "--net", "true"],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            check=False, timeout=5,
        )
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def main(argv):
    # Ctrl+C reaches the whole foreground group. The command decides how to stop; the relay must
    # outlive it, or calls in flight are cut (ADR-137). bwrap inherits SIG_IGN and also survives.
    # The inner relay uses a handler, which exec resets, so the command itself gets the signal.
    inner = bool(argv) and argv[0] in (_INNER, _INNER_BWRAP)
    signal.signal(signal.SIGINT, (lambda *_: None) if inner else signal.SIG_IGN)
    if len(argv) > 3 and argv[0] == _INNER and argv[2] == "--":
        return _inside(argv[1], argv[3:])
    if len(argv) > 3 and argv[0] == _INNER_BWRAP and argv[2] == "--":
        return _inside_bwrap(argv[1], argv[3:])
    host_port = GATEWAY[1]
    if len(argv) >= 2 and argv[0] == "--host-port":
        try:
            host_port = int(argv[1])
            if not 1024 <= host_port <= 65535:
                raise ValueError
        except ValueError:
            print("Host port must be in [1024, 65535]", file=sys.stderr)
            return 2
        argv = argv[2:]
    if len(argv) < 2 or argv[0] != "--":
        print(__doc__, file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory(prefix="amkl-gw-") as directory:
        path = str(Path(directory) / "gateway.sock")
        with socket.socket(socket.AF_UNIX) as server:
            server.bind(path)
            server.listen()
            _relay(server, socket.AF_INET, (GATEWAY[0], host_port))
            if not _unshare_supported() and shutil.which("bwrap"):
                return subprocess.call([
                    "bwrap", "--dev-bind", "/", "/", "--unshare-user", "--unshare-net",
                    "--uid", str(os.getuid()), "--gid", str(os.getgid()), "--cap-drop", "ALL",
                    "--", sys.executable, os.path.abspath(__file__), _INNER_BWRAP, path, *argv,
                ])
            return subprocess.call([
                "unshare", "--user", "--map-current-user", "--keep-caps", "--net",
                sys.executable, os.path.abspath(__file__), _INNER, path, *argv,
            ])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
