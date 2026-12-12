"""
Reglages de partie co-op (LAN / Radmin).

Principe : l'hote choisit les reglages, TOUS les joueurs les recoivent
et jouent avec les memes valeurs. Personne n'a d'avantage individuel.

Le fichier game_settings.json est la reference partagee entre le menu
d'hote et le jeu/le mod.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field, replace

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game_settings.json")

# Bornes de securite : on evite les valeurs absurdes qui font planter le jeu
SPEED_MIN = 0.5
SPEED_MAX = 3.0


@dataclass
class GameSettings:
    """Reglages communs, identiques pour tous les joueurs de la partie."""

    server_speed: float = 1.0          # vitesse globale du serveur (tout le monde)
    game_mode: str = "teamdeathmatch"
    map_name: str = "mp_jup_shipment_alt"
    max_players: int = 6
    round_time_minutes: int = 10
    respawn_time_seconds: float = 3.0
    friendly_fire: bool = False
    gravity_scale: float = 1.0

    def clamped(self) -> "GameSettings":
        """Ramene toutes les valeurs dans des bornes raisonnables."""
        s = max(SPEED_MIN, min(SPEED_MAX, round(float(self.server_speed), 2)))
        g = max(0.3, min(1.5, round(float(self.gravity_scale), 2)))
        return replace(
            self,
            server_speed=s,
            gravity_scale=g,
            max_players=max(2, min(32, int(self.max_players))),
            round_time_minutes=max(1, min(60, int(self.round_time_minutes))),
            respawn_time_seconds=max(0.5, min(15.0, round(float(self.respawn_time_seconds), 1))),
        )

    def to_dict(self) -> dict:
        return asdict(self.clamped())

    @classmethod
    def from_dict(cls, data: dict) -> "GameSettings":
        fields = cls.__dataclass_fields__.keys()
        clean = {k: v for k, v in (data or {}).items() if k in fields}
        return cls(**clean).clamped()

    def save(self, path: str = CONFIG_PATH) -> None:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, indent=4, ensure_ascii=False)

    @classmethod
    def load(cls, path: str = CONFIG_PATH) -> "GameSettings":
        if not os.path.exists(path):
            return cls()
        try:
            with open(path, encoding="utf-8") as fh:
                return cls.from_dict(json.load(fh))
        except (json.JSONDecodeError, OSError, TypeError, ValueError):
            return cls()


def speed_label(speed: float) -> str:
    """Petit libelle lisible pour l'UI : 1.0 -> x1.0, 0.75 -> x0.75."""
    return f"x{speed:.2f}".rstrip("0").rstrip(".")
