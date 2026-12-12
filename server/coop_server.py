"""
Serveur d'hote co-op (LAN / Radmin VPN).

- L'hote lance ce serveur ; il tient le lobby et les reglages de partie.
- Les joueurs rejoignent avec un CODE d'invitation (6 caracteres), pas une IP.
- Chaque changement de reglage (ex: vitesse du serveur) est diffuse a TOUS
  les joueurs : tout le monde joue avec la meme valeur.
- Protocole : une ligne JSON par message, termine par \\n (TCP).

Usage :
    python coop_server.py --port 27015 [--host 0.0.0.0]
"""

from __future__ import annotations

import argparse
import json
import secrets
import socket
import threading
import time
from dataclasses import dataclass, field
from typing import Optional

try:
    from .game_settings import GameSettings, speed_label
except ImportError:  # lance directement : python coop_server.py
    from game_settings import GameSettings, speed_label

CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # sans I/O/0/1 (lisibilite)
DEFAULT_PORT = 27015
MAX_MESSAGE = 64 * 1024


def new_invite_code() -> str:
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(6))


@dataclass
class Client:
    sock: socket.socket
    addr: tuple
    name: str = "Player"
    is_host: bool = False
    alive: bool = True
    send_lock: threading.Lock = field(default_factory=threading.Lock)

    def send(self, payload: dict) -> None:
        data = (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")
        with self.send_lock:
            try:
                self.sock.sendall(data)
            except OSError:
                self.alive = False


class CoopServer:
    def __init__(self, host: str = "0.0.0.0", port: int = DEFAULT_PORT,
                 settings: Optional[GameSettings] = None, invite_code: Optional[str] = None,
                 first_client_is_host: bool = True):
        # Menu local (interface sur le PC de l'hote) : l'hote est deja la personne
        # devant l'ecran, donc aucun client connecte ne doit devenir hote.
        # Serveur lance seul en ligne de commande : le 1er joueur qui se connecte
        # devient hote (comportement historique, couvert par les tests).
        self.first_client_is_host = first_client_is_host
        self.settings = (settings or GameSettings()).clamped()
        self.invite_code = invite_code or new_invite_code()
        self.clients: list[Client] = []
        self._lock = threading.Lock()
        self._running = False
        self._sock: Optional[socket.socket] = None
        self._sock_ready = threading.Event()
        self.host_addr, self.port = host, port

    # ---------- cycle de vie ----------

    def start(self) -> None:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind((self.host_addr, self.port))
        self._sock.listen(16)
        self._sock.settimeout(0.5)
        self.port = self._sock.getsockname()[1]
        self._running = True
        self._sock_ready.set()
        threading.Thread(target=self._accept_loop, daemon=True).start()

    def wait_ready(self, timeout: float = 5.0) -> bool:
        return self._sock_ready.wait(timeout)

    def stop(self) -> None:
        self._running = False
        try:
            if self._sock:
                self._sock.close()
        except OSError:
            pass
        with self._lock:
            for c in list(self.clients):
                c.alive = False
                try:
                    c.sock.close()
                except OSError:
                    pass
            self.clients.clear()

    # ---------- connexions ----------

    def _accept_loop(self) -> None:
        while self._running and self._sock:
            try:
                conn, addr = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            conn.settimeout(None)
            threading.Thread(target=self._client_loop, args=(conn, addr), daemon=True).start()

    def _client_loop(self, conn: socket.socket, addr: tuple) -> None:
        client = Client(sock=conn, addr=addr)
        buf = b""
        authenticated = False
        try:
            while self._running and client.alive:
                chunk = conn.recv(4096)
                if not chunk:
                    break
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    if len(line) > MAX_MESSAGE:
                        client.alive = False
                        break
                    try:
                        msg = json.loads(line.decode("utf-8"))
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        continue
                    authenticated = self._handle(client, msg, authenticated)
        except OSError:
            pass
        finally:
            self._drop(client)

    def _handle(self, client: Client, msg: dict, authenticated: bool) -> bool:
        kind = msg.get("type")

        if kind == "hello":
            if authenticated:
                return True
            code = str(msg.get("code", "")).strip().upper()
            if code != self.invite_code:
                client.send({"type": "error", "message": "Code d'invitation invalide."})
                return False
            name = str(msg.get("name") or "Player")[:24]
            with self._lock:
                already_host = self.first_client_is_host and not self.clients
                client.name = name
                client.is_host = already_host
                self.clients.append(client)
            client.send({
                "type": "welcome",
                "name": client.name,
                "is_host": client.is_host,
                "settings": self.settings.to_dict(),
                "invite_code": self.invite_code if client.is_host else None,
            })
            self.broadcast({"type": "system", "message": f"{client.name} a rejoint la partie."},
                           skip=client)
            self._broadcast_player_list()
            return True

        if not authenticated:
            client.send({"type": "error", "message": "Envoyez d'abord hello."})
            return False

        if kind == "chat":
            text = str(msg.get("text", ""))[:200]
            if text:
                self.broadcast({"type": "chat", "from": client.name, "text": text})
        elif kind == "set_settings":
            if not client.is_host:
                client.send({"type": "error", "message": "Seul l'hote peut changer les reglages."})
                return True
            with self._lock:
                self.settings = GameSettings.from_dict(msg.get("settings") or {})
                new_settings = self.settings.to_dict()
            self.broadcast({"type": "settings", "settings": new_settings,
                            "by": client.name})
            self.broadcast({"type": "system",
                            "message": f"Vitesse du serveur : {speed_label(new_settings['server_speed'])} (tout le monde)"})
        elif kind == "ping":
            client.send({"type": "pong", "t": msg.get("t")})
        return True

    def _drop(self, client: Client) -> None:
        client.alive = False
        with self._lock:
            if client in self.clients:
                self.clients.remove(client)
                was_host = client.is_host
            else:
                return
            # Si l'hote part, le plus ancien joueur restant devient hote
            if was_host and self.clients:
                self.clients[0].is_host = True
                self.clients[0].send({"type": "promoted_host"})
        try:
            client.sock.close()
        except OSError:
            pass
        self.broadcast({"type": "system", "message": f"{client.name} a quitte la partie."})
        self._broadcast_player_list()

    # ---------- diffusion ----------

    def _broadcast_player_list(self) -> None:
        with self._lock:
            players = [{"name": c.name, "is_host": c.is_host} for c in self.clients if c.alive]
        self.broadcast({"type": "players", "players": players})

    def broadcast(self, payload: dict, skip: Optional[Client] = None) -> None:
        with self._lock:
            targets = [c for c in self.clients if c.alive and c is not skip]
        for c in targets:
            c.send(payload)

    def update_settings(self, settings: GameSettings) -> None:
        """Changera les reglages depuis le menu d'hote local (sans client TCP)."""
        self.settings = settings.clamped()
        self.broadcast({"type": "settings", "settings": self.settings.to_dict(), "by": "Hote"})
        self.broadcast({"type": "system",
                        "message": f"Vitesse du serveur : {speed_label(self.settings.server_speed)} (tout le monde)"})


# ---------- client ----------

class CoopClient:
    """Client joueur : se connecte avec un code, recoit les reglages communs."""

    def __init__(self) -> None:
        self.sock: Optional[socket.socket] = None
        self.settings = GameSettings()
        self.is_host = False
        self.players: list[dict] = []
        self.on_message = None  # callable(dict)
        self._buf = b""  # reste lu apres le message welcome (evite de perdre des messages)

    def connect(self, host: str, port: int, code: str, name: str, timeout: float = 6.0) -> dict:
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(None)
        self._send({"type": "hello", "code": code.strip().upper(), "name": name})
        welcome = self._recv_one(timeout=timeout)
        if not welcome or welcome.get("type") != "welcome":
            msg = (welcome or {}).get("message", "Connexion refusee")
            self.close()
            raise ConnectionError(msg)
        self.settings = GameSettings.from_dict(welcome.get("settings") or {})
        self.is_host = bool(welcome.get("is_host"))
        threading.Thread(target=self._recv_loop, daemon=True).start()
        return welcome

    def _send(self, payload: dict) -> None:
        if not self.sock:
            raise ConnectionError("Non connecte")
        self.sock.sendall((json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))

    def _recv_one(self, timeout: float = 6.0) -> Optional[dict]:
        assert self.sock
        self.sock.settimeout(timeout)
        buf = b""
        try:
            while b"\n" not in buf:
                chunk = self.sock.recv(4096)
                if not chunk:
                    return None
                buf += chunk
        except socket.timeout:
            return None
        line, _, rest = buf.partition(b"\n")
        self._buf = rest
        try:
            return json.loads(line.decode("utf-8"))
        except json.JSONDecodeError:
            return None

    def _recv_loop(self) -> None:
        assert self.sock
        buf = self._buf
        self._buf = b""
        try:
            while True:
                chunk = self.sock.recv(4096)
                if not chunk:
                    break
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    try:
                        msg = json.loads(line.decode("utf-8"))
                    except json.JSONDecodeError:
                        continue
                    if msg.get("type") == "settings":
                        self.settings = GameSettings.from_dict(msg.get("settings") or {})
                    elif msg.get("type") == "players":
                        self.players = msg.get("players", [])
                    elif msg.get("type") == "promoted_host":
                        self.is_host = True
                    elif msg.get("type") == "welcome":
                        self.is_host = bool(msg.get("is_host"))
                    if self.on_message:
                        self.on_message(msg)
        except OSError:
            pass

    def set_settings(self, settings: GameSettings) -> None:
        self._send({"type": "set_settings", "settings": settings.to_dict()})

    def send_chat(self, text: str) -> None:
        self._send({"type": "chat", "text": text})

    def close(self) -> None:
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None


def main() -> None:
    parser = argparse.ArgumentParser(description="Serveur d'hote co-op MW III")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()

    server = CoopServer(args.host, args.port)
    server.start()
    print(f"Serveur co-op demarre sur le port {server.port}")
    print(f"CODE D'INVITATION : {server.invite_code}")
    print("Ctrl+C pour arreter.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nArret du serveur...")
        server.stop()


if __name__ == "__main__":
    main()
