"""Inspect the Linux network containment used by the ADR-062 bridge."""

import fcntl
import os
from pathlib import Path
import socket
import sys


_NS_GET_USERNS = 0xB701  # linux/nsfs.h
_CAPS = ("CapInh", "CapPrm", "CapEff", "CapBnd", "CapAmb")
_GATEWAY_ADDRESS = f"{int.from_bytes(socket.inet_aton('127.0.0.1'), sys.byteorder):08X}:{20128:04X}"


def gateway_network_isolated() -> bool:
    """Require a private, unprivileged loopback with only the bridge listener."""
    try:
        uid_map = Path("/proc/self/uid_map").read_text().split()
        if len(uid_map) != 3 or uid_map[0] != str(os.getuid()) or uid_map[2] != "1":
            return False
        with open("/proc/self/ns/net", "rb") as namespace:
            owner = fcntl.ioctl(namespace.fileno(), _NS_GET_USERNS)
            try:
                if os.fstat(owner).st_ino != os.stat("/proc/self/ns/user").st_ino:
                    return False
            finally:
                os.close(owner)
        status = dict(line.split(":", 1) for line in Path("/proc/self/status").read_text().splitlines())
        if status["NoNewPrivs"].strip() != "1" or any(int(status[key], 16) for key in _CAPS):
            return False
        if [name for _, name in socket.if_nameindex()] != ["lo"]:
            return False
        if len(Path("/proc/net/route").read_text().splitlines()) != 1:
            return False
        listeners = []
        for table in ("tcp", "tcp6"):
            for row in Path(f"/proc/net/{table}").read_text().splitlines()[1:]:
                _, local_address, _, state, *_ = row.split()
                if state == "0A":  # TCP_LISTEN
                    listeners.append(local_address)
        return listeners == [_GATEWAY_ADDRESS]
    except (OSError, ValueError, KeyError):
        return False
