from __future__ import annotations

import json
import socket
from typing import Any, Dict, Optional, Tuple


def get_local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except OSError:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip


class LanSession:
    def __init__(self, conn: socket.socket, server_sock: Optional[socket.socket] = None) -> None:
        self.conn = conn
        self.server_sock = server_sock
        self._buf = b""

    def send(self, payload: Dict[str, Any]) -> None:
        raw = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
        self.conn.sendall(raw)

    def recv(self, timeout: Optional[float] = None) -> Optional[Dict[str, Any]]:
        self.conn.settimeout(timeout)
        while b"\n" not in self._buf:
            try:
                chunk = self.conn.recv(4096)
            except socket.timeout:
                return None
            except OSError:
                return {"type": "disconnect"}
            if not chunk:
                return {"type": "disconnect"}
            self._buf += chunk
        line, self._buf = self._buf.split(b"\n", 1)
        try:
            obj = json.loads(line.decode("utf-8"))
            if isinstance(obj, dict):
                return obj
        except (UnicodeDecodeError, json.JSONDecodeError):
            pass
        return None

    def close(self) -> None:
        try:
            self.conn.close()
        except OSError:
            pass
        if self.server_sock is not None:
            try:
                self.server_sock.close()
            except OSError:
                pass


def host_lan_game(
    port: int = 5050,
    host_name: str = "Host",
    pin: str = "",
    accept_timeout: float = 120.0,
) -> Tuple[LanSession, str]:
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", port))
    srv.listen(1)
    srv.settimeout(accept_timeout)
    try:
        conn, _ = srv.accept()
    except Exception:
        srv.close()
        raise
    sess = LanSession(conn, srv)
    hello = sess.recv(timeout=15.0)
    if not hello or hello.get("type") != "hello":
        sess.close()
        raise ConnectionError("Handshake LAN tidak valid.")
    if pin and str(hello.get("pin", "")) != pin:
        sess.send({"type": "reject", "reason": "PIN ruangan salah!"})
        sess.close()
        raise PermissionError("Tamu memasukkan PIN salah.")
    guest_name = str(hello.get("name", "Tamu")).strip() or "Tamu"
    sess.send({"type": "welcome", "name": host_name})
    return sess, guest_name


def join_lan_game(
    host_ip: str,
    port: int = 5050,
    guest_name: str = "Tamu",
    pin: str = "",
    connect_timeout: float = 15.0,
) -> Tuple[LanSession, str]:
    conn = socket.create_connection((host_ip.strip(), port), timeout=connect_timeout)
    sess = LanSession(conn)
    sess.send({"type": "hello", "name": guest_name, "pin": pin})
    reply = sess.recv(timeout=15.0)
    if not reply:
        sess.close()
        raise ConnectionError("Tidak ada balasan dari Host.")
    if reply.get("type") == "reject":
        reason = str(reply.get("reason", "Koneksi ditolak."))
        sess.close()
        raise PermissionError(reason)
    if reply.get("type") != "welcome":
        sess.close()
        raise ConnectionError("Balasan Host tidak dikenali.")
    host_label = str(reply.get("name", "Host")).strip() or "Host"
    return sess, host_label
