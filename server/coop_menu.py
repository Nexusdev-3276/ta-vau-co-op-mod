"""
Menu Co-op MW III — interface d'hote et de joueur.

Lance-le avec Host-Menu.bat (ou : python coop_menu.py).

- Onglet HOTE  : cree le serveur, affiche le code d'invitation, regle la
                 vitesse du serveur (pour TOUT LE MONDE), la map, etc.
- Onglet REJOINDRE : se connecte avec un code (pas besoin d'IP pour les potes).
"""

from __future__ import annotations

import os
import socket
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from coop_server import DEFAULT_PORT, CoopClient, CoopServer  # noqa: E402
from game_settings import SPEED_MAX, SPEED_MIN, GameSettings, speed_label  # noqa: E402

MODES = ["teamdeathmatch", "freeforall", "searchdestroy", "domination", "frontline"]
MAPS = [
    "mp_jup_shipment_alt", "mp_jup_rust", "mp_jup_terminal", "mp_jup_highrise",
    "mp_jup_favela", "mp_jup_scrapyard", "mp_jup_skidrow", "mp_jup_crash",
]
ACCENT = "#e8452c"
BG = "#1b1b1f"
PANEL = "#25252b"
FG = "#f2f2f2"


def local_ip() -> str:
    """Meilleure IP locale. Avec Radmin VPN, l'IP 26.x.x.x est prioritaire :
    c'est celle-la que ton pote doit utiliser pour te joindre."""
    try:
        ips = socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        ips = []
    radmin = [ip for ip in ips if ip.startswith("26.")]
    if radmin:
        return radmin[0]
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return ips[0] if ips else "127.0.0.1"


class CoopMenu(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Co-op MW III — Menu")
        self.geometry("780x680")
        self.configure(bg=BG)
        self.minsize(720, 620)

        self.server: CoopServer | None = None
        self.client: CoopClient | None = None
        self.settings = GameSettings.load()
        self._speed_var = tk.DoubleVar(value=self.settings.server_speed)
        self._build_styles()
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ---------- styles ----------

    def _build_styles(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(".", background=BG, foreground=FG, fieldbackground=PANEL)
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("TLabel", background=BG, foreground=FG)
        style.configure("Panel.TLabel", background=PANEL, foreground=FG)
        style.configure("Title.TLabel", background=BG, foreground=ACCENT, font=("Segoe UI", 18, "bold"))
        style.configure("Huge.TLabel", background=BG, foreground=ACCENT, font=("Consolas", 30, "bold"))
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL, foreground=FG, padding=(18, 8))
        style.map("TNotebook.Tab", background=[("selected", ACCENT)], foreground=[("selected", "white")])
        style.configure("TButton", background=PANEL, foreground=FG, padding=(10, 6))
        style.map("TButton", background=[("active", ACCENT)])
        style.configure("Accent.TButton", background=ACCENT, foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("active", "#ff6a50")])
        style.configure("Horizontal.TScale", background=BG)

    # ---------- UI ----------

    def _build_ui(self) -> None:
        header = ttk.Frame(self)
        header.pack(fill="x", padx=16, pady=(14, 4))
        ttk.Label(header, text="Co-op  —  Modern Warfare III", style="Title.TLabel").pack(side="left")
        self.status = ttk.Label(header, text="Hors ligne", foreground="#9aa0a6")
        self.status.pack(side="right")

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=16, pady=8)

        self._build_host_tab(nb)
        self._build_join_tab(nb)
        self._build_help_tab(nb)

    def _build_host_tab(self, nb: ttk.Notebook) -> None:
        tab = ttk.Frame(nb, padding=14)
        nb.add(tab, text="HÉBERGER")

        code_box = ttk.Frame(tab, style="Panel.TFrame", padding=14)
        code_box.pack(fill="x", pady=(0, 12))
        ttk.Label(code_box, text="CODE D'INVITATION", style="Panel.TLabel",
                  font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.code_label = tk.Label(code_box, text="- - - - - -", bg=PANEL, fg=ACCENT,
                                   font=("Consolas", 26, "bold"))
        self.code_label.pack(anchor="w")
        self.code_hint = ttk.Label(code_box, text="Envoie ce code à ton pote. Pas besoin d'IP.",
                                   style="Panel.TLabel")
        self.code_hint.pack(anchor="w")
        self.ip_label = ttk.Label(code_box, text=f"IP locale : {local_ip()}   •   Port : {DEFAULT_PORT}",
                                  style="Panel.TLabel", foreground="#9aa0a6")
        self.ip_label.pack(anchor="w", pady=(6, 0))

        # Vitesse du serveur (TOUT LE MONDE)
        speed = ttk.Frame(tab, style="Panel.TFrame", padding=14)
        speed.pack(fill="x", pady=(0, 12))
        row = ttk.Frame(speed, style="Panel.TFrame")
        row.pack(fill="x")
        ttk.Label(row, text="VITESSE DU SERVEUR", style="Panel.TLabel",
                  font=("Segoe UI", 9, "bold")).pack(side="left")
        self.speed_label = ttk.Label(row, text=speed_label(self.settings.server_speed),
                                     style="Panel.TLabel", foreground=ACCENT,
                                     font=("Consolas", 16, "bold"))
        self.speed_label.pack(side="right")
        self.speed_scale = ttk.Scale(speed, from_=SPEED_MIN, to=SPEED_MAX, variable=self._speed_var,
                                     command=self._on_speed_slide)
        self.speed_scale.pack(fill="x", pady=8)
        ttk.Label(speed, text="S'applique à TOUS les joueurs de la partie (0.5x à 3x).",
                  style="Panel.TLabel", foreground="#9aa0a6").pack(anchor="w")

        # Reglages de partie
        grid = ttk.Frame(tab, style="Panel.TFrame", padding=14)
        grid.pack(fill="x", pady=(0, 12))
        ttk.Label(grid, text="RÉGLAGES DE PARTIE", style="Panel.TLabel",
                  font=("Segoe UI", 9, "bold")).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        ttk.Label(grid, text="Mode", style="Panel.TLabel").grid(row=1, column=0, sticky="w")
        self.mode_var = tk.StringVar(value=self.settings.game_mode)
        ttk.Combobox(grid, textvariable=self.mode_var, values=MODES, state="readonly",
                     width=20).grid(row=1, column=1, sticky="w", padx=8, pady=4)

        ttk.Label(grid, text="Map", style="Panel.TLabel").grid(row=1, column=2, sticky="w", padx=(12, 0))
        self.map_var = tk.StringVar(value=self.settings.map_name)
        ttk.Combobox(grid, textvariable=self.map_var, values=MAPS, state="readonly",
                     width=24).grid(row=1, column=3, sticky="w", padx=8, pady=4)

        ttk.Label(grid, text="Joueurs max", style="Panel.TLabel").grid(row=2, column=0, sticky="w")
        self.max_var = tk.IntVar(value=self.settings.max_players)
        ttk.Spinbox(grid, from_=2, to=32, textvariable=self.max_var, width=6).grid(
            row=2, column=1, sticky="w", padx=8, pady=4)

        ttk.Label(grid, text="Durée (min)", style="Panel.TLabel").grid(row=2, column=2, sticky="w", padx=(12, 0))
        self.time_var = tk.IntVar(value=self.settings.round_time_minutes)
        ttk.Spinbox(grid, from_=1, to=60, textvariable=self.time_var, width=6).grid(
            row=2, column=3, sticky="w", padx=8, pady=4)

        btns = ttk.Frame(tab)
        btns.pack(fill="x", pady=(4, 8))
        self.host_btn = ttk.Button(btns, text="Démarrer le serveur", style="Accent.TButton",
                                   command=self._toggle_host)
        self.host_btn.pack(side="left")
        self.apply_btn = ttk.Button(btns, text="Appliquer les réglages", command=self._apply_settings,
                                    state="disabled")
        self.apply_btn.pack(side="left", padx=8)

        self.log = tk.Text(tab, height=6, bg=PANEL, fg=FG, relief="flat", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True)
        self._log("Prêt. Clique sur « Démarrer le serveur ».")

    def _build_join_tab(self, nb: ttk.Notebook) -> None:
        tab = ttk.Frame(nb, padding=14)
        nb.add(tab, text="REJOINDRE")

        box = ttk.Frame(tab, style="Panel.TFrame", padding=14)
        box.pack(fill="x")
        ttk.Label(box, text="Adresse de l'hôte", style="Panel.TLabel").grid(row=0, column=0, sticky="w")
        self.host_var = tk.StringVar(value=local_ip())
        ttk.Entry(box, textvariable=self.host_var, width=24).grid(row=0, column=1, padx=8, pady=4, sticky="w")

        ttk.Label(box, text="Port", style="Panel.TLabel").grid(row=0, column=2, sticky="w", padx=(12, 0))
        self.port_var = tk.StringVar(value=str(DEFAULT_PORT))
        ttk.Entry(box, textvariable=self.port_var, width=8).grid(row=0, column=3, padx=8, pady=4, sticky="w")

        ttk.Label(box, text="Code d'invitation", style="Panel.TLabel").grid(row=1, column=0, sticky="w")
        self.join_code_var = tk.StringVar()
        ttk.Entry(box, textvariable=self.join_code_var, width=14,
                  font=("Consolas", 14)).grid(row=1, column=1, padx=8, pady=4, sticky="w")

        ttk.Label(box, text="Ton pseudo", style="Panel.TLabel").grid(row=1, column=2, sticky="w", padx=(12, 0))
        self.name_var = tk.StringVar(value="Player")
        ttk.Entry(box, textvariable=self.name_var, width=14).grid(row=1, column=3, padx=8, pady=4, sticky="w")

        self.join_btn = ttk.Button(tab, text="Rejoindre la partie", style="Accent.TButton",
                                   command=self._toggle_join)
        self.join_btn.pack(anchor="w", pady=10)

        info = ttk.Frame(tab, style="Panel.TFrame", padding=14)
        info.pack(fill="both", expand=True)
        self.join_info = ttk.Label(info, text="Non connecté.", style="Panel.TLabel", justify="left")
        self.join_info.pack(anchor="w")

    def _build_help_tab(self, nb: ttk.Notebook) -> None:
        tab = ttk.Frame(nb, padding=14)
        nb.add(tab, text="AIDE")
        txt = tk.Text(tab, bg=PANEL, fg=FG, relief="flat", font=("Segoe UI", 10), wrap="word")
        txt.pack(fill="both", expand=True)
        txt.insert("1.0", HELP_TEXT)
        txt.configure(state="disabled")

    # ---------- actions ----------

    def _log(self, text: str) -> None:
        self.log.insert("end", time.strftime("[%H:%M:%S] ") + text + "\n")
        self.log.see("end")

    def _on_speed_slide(self, _value=None) -> None:
        self.speed_label.configure(text=speed_label(round(self._speed_var.get(), 2)))

    def _collect_settings(self) -> GameSettings:
        return GameSettings(
            server_speed=round(self._speed_var.get(), 2),
            game_mode=self.mode_var.get(),
            map_name=self.map_var.get(),
            max_players=self.max_var.get(),
            round_time_minutes=self.time_var.get(),
        ).clamped()

    def _toggle_host(self) -> None:
        if self.server is None:
            try:
                # first_client_is_host=False : TOI tu es l'hote (tu es devant le menu),
                # un joueur qui se connecte ne devient donc pas hote a ta place.
                server = CoopServer("0.0.0.0", DEFAULT_PORT, self._collect_settings(),
                                    first_client_is_host=False)
                server.start()
                if not server.wait_ready(5):
                    raise OSError("Le serveur n'a pas démarré")
            except OSError as exc:
                messagebox.showerror("Erreur réseau",
                                     f"Impossible d'ouvrir le port {DEFAULT_PORT}.\n\n{exc}")
                return
            self.server = server
            self.code_label.configure(text=server.invite_code)
            self.host_btn.configure(text="Arrêter le serveur")
            self.apply_btn.configure(state="normal")
            self.status.configure(text=f"Serveur en ligne • port {server.port}", foreground="#56d364")
            self.ip_label.configure(text=f"IP locale : {local_ip()}   •   Port : {server.port}")
            self._log(f"Serveur démarré. Code : {server.invite_code}")
            threading.Thread(target=self._watch_players, daemon=True).start()
        else:
            self.server.stop()
            self.server = None
            self.code_label.configure(text="- - - - - -")
            self.host_btn.configure(text="Démarrer le serveur")
            self.apply_btn.configure(state="disabled")
            self.status.configure(text="Hors ligne", foreground="#9aa0a6")
            self._log("Serveur arrêté.")

    def _apply_settings(self) -> None:
        if not self.server:
            return
        s = self._collect_settings()
        s.save()
        self.server.update_settings(s)
        self.settings = s
        self._log(f"Réglages appliqués — vitesse {speed_label(s.server_speed)} pour tout le monde.")

    def _watch_players(self) -> None:
        last = -1
        while self.server is not None:
            names = [c.name for c in list(self.server.clients) if c.alive]
            if len(names) != last:
                last = len(names)
                self.after(0, self._log, f"Joueurs ({len(names)}) : {', '.join(names) or '—'}")
            time.sleep(0.5)

    def _toggle_join(self) -> None:
        if self.client is not None:
            self.client.close()
            self.client = None
            self.join_btn.configure(text="Rejoindre la partie")
            self.join_info.configure(text="Non connecté.")
            return
        try:
            port = int(self.port_var.get())
        except ValueError:
            messagebox.showerror("Port invalide", "Le port doit être un nombre.")
            return
        client = CoopClient()
        client.on_message = self._on_message
        try:
            client.connect(self.host_var.get().strip(), port,
                           self.join_code_var.get(), self.name_var.get().strip() or "Player")
        except (ConnectionError, OSError) as exc:
            messagebox.showerror("Connexion impossible", str(exc))
            return
        self.client = client
        self.join_btn.configure(text="Quitter la partie")
        role = "HÔTE" if client.is_host else "JOUEUR"
        self.join_info.configure(
            text=f"Connecté — {role}\nVitesse du serveur : {speed_label(client.settings.server_speed)}"
                 f"\nMap : {client.settings.map_name}   •   Mode : {client.settings.game_mode}")
        self.status.configure(text="Connecté à la partie", foreground="#56d364")

    def _on_message(self, msg: dict) -> None:
        def apply() -> None:
            if msg.get("type") == "settings" and self.client:
                s = self.client.settings
                self.join_info.configure(
                    text=("Connecté — HÔTE" if self.client.is_host else "Connecté — JOUEUR") +
                         f"\nVitesse du serveur : {speed_label(s.server_speed)}"
                         f"\nMap : {s.map_name}   •   Mode : {s.game_mode}")
            elif msg.get("type") == "system":
                if self.server is None:
                    self._log(msg.get("message", ""))
        self.after(0, apply)

    def _on_close(self) -> None:
        if self.server:
            self.server.stop()
        if self.client:
            self.client.close()
        self.destroy()


HELP_TEXT = """CO-OP MW III — COMMENT JOUER AVEC TON POTE

1. TOI (hôte)
   • Onglet HÉBERGER → clique « Démarrer le serveur ».
   • Un CODE d'invitation s'affiche (6 caractères).
   • Règle la VITESSE DU SERVEUR, la map et le mode, puis « Appliquer ».

2. TON POTE
   • Ouvre ce même menu (Host-Menu.bat), onglet REJOINDRE.
   • Adresse de l'hôte : ton IP (souvent 26.x.x.x avec Radmin VPN).
   • Code d'invitation : il tape le code de 6 caractères.
   • Clique « Rejoindre la partie ».

3. LA VITESSE
   La vitesse du serveur est choisie par l'hôte et s'applique à TOUS
   les joueurs en même temps. Personne ne peut la modifier seul.

RADMIN VPN
   • Crée un réseau privé sur l'hôte, ton pote le rejoint avec le mot de passe.
   • Les deux PC doivent être en vert dans Radmin.
   • Autorise cod23-cod.exe dans le pare-feu Windows (réseaux privé ET public).

CODES DE JEU
   • Noclip : touche N    •    Menu du jeu : touche INS
   • Le code refuse les mauvais codes d'invitation : personne d'autre ne peut entrer.
"""


def main() -> None:
    try:
        app = CoopMenu()
    except tk.TclError as exc:
        print("Impossible d'ouvrir le menu (Tkinter) :", exc)
        print("Essaie de relancer via Host-Menu.bat.")
        return
    app.mainloop()


if __name__ == "__main__":
    main()
