"""
Tests du serveur co-op (sans interface graphique).

Lance :  python -m pytest test_coop.py -v
   ou :  python test_coop.py
"""

from __future__ import annotations

import os
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from coop_server import CoopClient, CoopServer, new_invite_code  # noqa: E402
from game_settings import GameSettings, speed_label  # noqa: E402


def wait_until(predicate, timeout: float = 3.0, step: float = 0.02) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        if predicate():
            return True
        time.sleep(step)
    return predicate()


class SettingsTest(unittest.TestCase):
    def test_speed_is_clamped(self):
        self.assertEqual(GameSettings(server_speed=99).clamped().server_speed, 3.0)
        self.assertEqual(GameSettings(server_speed=-4).clamped().server_speed, 0.5)

    def test_unknown_keys_are_ignored(self):
        s = GameSettings.from_dict({"server_speed": 1.5, "aimbot": True, "speed_hack": 9})
        self.assertEqual(s.server_speed, 1.5)
        self.assertFalse(hasattr(s, "aimbot"))

    def test_labels(self):
        self.assertEqual(speed_label(1.0), "x1")
        self.assertEqual(speed_label(1.5), "x1.5")
        self.assertEqual(speed_label(0.75), "x0.75")

    def test_invite_code_shape(self):
        code = new_invite_code()
        self.assertEqual(len(code), 6)
        self.assertNotIn("0", code)
        self.assertNotIn("O", code)


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.server = CoopServer("127.0.0.1", 0)  # port libre automatique
        self.server.start()
        self.assertTrue(self.server.wait_ready())
        self.port = self.server.port
        self.code = self.server.invite_code
        self.clients: list[CoopClient] = []

    def tearDown(self):
        for c in self.clients:
            c.close()
        self.server.stop()

    def connect(self, name: str) -> CoopClient:
        c = CoopClient()
        c.connect("127.0.0.1", self.port, self.code, name)
        self.clients.append(c)
        return c

    def test_host_is_first_and_gets_code(self):
        c = self.connect("Hote")
        self.assertTrue(c.is_host)

    def test_bad_code_is_rejected(self):
        c = CoopClient()
        with self.assertRaises(ConnectionError):
            c.connect("127.0.0.1", self.port, "AAAAAA", "Intrus")

    def test_speed_is_shared_with_everyone(self):
        host = self.connect("Hote")
        guest = self.connect("Pote")
        self.assertFalse(guest.is_host)

        host.set_settings(GameSettings(server_speed=2.0))
        ok = wait_until(lambda: guest.settings.server_speed == 2.0
                        and host.settings.server_speed == 2.0)
        self.assertTrue(ok, "La vitesse doit etre identique pour tout le monde")
        self.assertEqual(self.server.settings.server_speed, 2.0)

    def test_guest_cannot_change_settings(self):
        self.connect("Hote")
        guest = self.connect("Pote")
        guest.set_settings(GameSettings(server_speed=3.0))
        time.sleep(0.3)
        self.assertEqual(self.server.settings.server_speed, 1.0)
        self.assertEqual(guest.settings.server_speed, 1.0)

    def test_player_list_updates(self):
        host = self.connect("Hote")
        self.connect("Pote")
        self.assertTrue(wait_until(lambda: len(host.players) == 2))

    def test_chat_is_broadcast(self):
        host = self.connect("Hote")
        guest = self.connect("Pote")
        received: list[dict] = []
        host.on_message = lambda m: received.append(m)
        wait_until(lambda: len(guest.players) == 2)
        guest.send_chat("salut")
        self.assertTrue(wait_until(lambda: any(
            m.get("type") == "chat" and m.get("text") == "salut" for m in received)))

    def test_local_host_menu_guest_is_not_host(self):
        # Cas du menu Tkinter : l'hote est devant l'ecran, le 1er joueur
        # connecte ne doit PAS devenir hote et ne peut pas changer la vitesse.
        local = CoopServer("127.0.0.1", 0, first_client_is_host=False)
        local.start()
        try:
            guest = CoopClient()
            guest.connect("127.0.0.1", local.port, local.invite_code, "Pote")
            self.clients.append(guest)
            self.assertFalse(guest.is_host)
            local.update_settings(GameSettings(server_speed=1.75))
            self.assertTrue(wait_until(lambda: guest.settings.server_speed == 1.75))
        finally:
            local.stop()

    def test_host_transfer_when_host_leaves(self):
        host = self.connect("Hote")
        guest = self.connect("Pote")
        wait_until(lambda: len(guest.players) == 2)
        host.close()
        self.assertTrue(wait_until(lambda: guest.is_host), "Le joueur restant doit devenir hote")


if __name__ == "__main__":
    unittest.main(verbosity=2)
