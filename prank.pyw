"""Prank "faux virus" : rien n'est lu, envoyé, modifié ni installé.

Arrêt : Gestionnaire des tâches, ou maintenir Échap pendant 2 secondes.
"""

import math
import os
import random
import struct
import subprocess
import sys
import tempfile
import time
import tkinter as tk
import wave
from tkinter import messagebox

try:
    import winsound
except ImportError:  # hors Windows : pas de son
    winsound = None

DUREE_PEUR = 45          # secondes avant la révélation
DISTANCE_DEPART = 2500   # mètres (entièrement inventés)
DELAI_ARMEMENT = 8       # le temps de s'éloigner du PC après "Oui"
VOLUME = 0.6             # le volume Windows n'est jamais modifié

CODE_FINI, CODE_SECOURS, CODE_ERREUR = 0, 3, 4
TAUX = 22050


# ---------------------------------------------------------------- sons
def ecrire_wav(chemin, echantillons):
    with wave.open(chemin, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(TAUX)
        f.writeframes(b"".join(
            struct.pack("<h", int(max(-1, min(1, s)) * VOLUME * 32767))
            for s in echantillons))


def son_angoissant():
    """Piste de la durée du prank, dont la tension monte jusqu'à la révélation."""
    n = TAUX * DUREE_PEUR
    piste = [0.0] * n
    hasard = random.Random(13)
    sin, exp, deux_pi = math.sin, math.exp, 2 * math.pi

    def ajouter(debut, duree, onde):
        i0 = int(debut * TAUX)
        for i in range(i0, min(n, i0 + int(duree * TAUX))):
            piste[i] += onde((i - i0) / TAUX)

    # fond : grappe de cordes dissonantes qui enfle, avec trémolo de plus en plus vif
    phase = 0.0
    for i in range(n):
        t = i / TAUX
        a = t / DUREE_PEUR
        phase += (5 + 9 * a) / TAUX
        tremolo = 0.65 + 0.35 * sin(deux_pi * phase)
        cordes = sum(sin(deux_pi * f * (1 + 0.06 * a) * t) for f in (220.0, 233.1, 311.1, 329.6))
        grave = sin(deux_pi * 46 * t) + sin(deux_pi * 48.5 * t)
        piste[i] = (0.04 + 0.07 * a) * cordes * tremolo + 0.13 * grave

    # battement de coeur : de 70 à 180 par minute
    t = 0.5
    while t < DUREE_PEUR:
        a = t / DUREE_PEUR
        for decalage, force in ((0.0, 0.8), (0.18, 0.55)):
            ajouter(t + decalage, 0.16,
                    lambda d, f=force: f * sin(deux_pi * (70 - 120 * d) * d) * exp(-20 * d))
        t += 60 / (70 + 110 * a)

    # tic-tac qui accélère dans la seconde moitié
    t = DUREE_PEUR * 0.4
    while t < DUREE_PEUR:
        ajouter(t, 0.03, lambda d: 0.3 * hasard.uniform(-1, 1) * exp(-220 * d))
        t += max(0.12, 0.6 * (1 - t / DUREE_PEUR))

    # stridences soudaines, de plus en plus rapprochées
    t = 6.0
    while t < DUREE_PEUR - 1:
        ajouter(t, 0.7, lambda d: 0.22 * exp(-5 * d) * sum(
            sin(deux_pi * f * d + 3 * sin(deux_pi * 7 * d)) for f in (1244.5, 1318.5, 1760.0)))
        t += hasard.uniform(2.5, 4.5) * (1.3 - t / DUREE_PEUR)

    # sirène montante sur les dix dernières secondes
    duree = min(10, DUREE_PEUR)
    ajouter(DUREE_PEUR - duree, duree,
            lambda d: 0.25 * (d / duree) ** 2 * sin(deux_pi * (200 * d + 45 * d * d)))

    return (math.tanh(1.3 * v) for v in piste)


def son_joyeux():
    """Petite mélodie de fête, en boucle."""
    do, re, mi, fa, sol, la, do2 = 523.3, 587.3, 659.3, 698.5, 784.0, 880.0, 1046.5
    melodie = [(do, 1), (mi, 1), (sol, 1), (do2, 2), (sol, 1), (do2, 3),
               (la, 1), (la, 1), (fa, 1), (sol, 2), (mi, 1), (re, 1), (do, 3)]
    for freq, temps in melodie:
        n = int(TAUX * 0.16 * temps)
        for i in range(n):
            t = i / TAUX
            enveloppe = min(1, i / 200) * (1 - i / n)
            yield enveloppe * (0.5 * math.sin(2 * math.pi * freq * t)
                               + 0.15 * math.sin(4 * math.pi * freq * t))


def jouer(chemin):
    if winsound:
        winsound.PlaySound(chemin, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)


def couper_son():
    if winsound:
        winsound.PlaySound(None, 0)


# ---------------------------------------------------------------- spectacle
class Spectacle:
    def __init__(self, dossier):
        self.peur = os.path.join(dossier, "peur.wav")
        self.fete = os.path.join(dossier, "fete.wav")
        ecrire_wav(self.peur, son_angoissant())
        ecrire_wav(self.fete, son_joyeux())

        self.root = tk.Tk()
        self.root.title("prank")
        self.root.configure(bg="black", cursor="none")
        # Pas de "toujours au premier plan" : le Gestionnaire des tâches doit
        # pouvoir passer devant.
        self.l = self.root.winfo_screenwidth()
        self.h = self.root.winfo_screenheight()
        self.root.geometry(f"{self.l}x{self.h}+0+0")
        self.root.attributes("-fullscreen", True)
        self.root.update()
        self.c = tk.Canvas(self.root, bg="black", highlightthickness=0, cursor="none")
        self.c.pack(fill="both", expand=True)

        self.code = CODE_SECOURS
        self.phase = "attente"
        self.debut = time.monotonic()
        self.echap_depuis = None
        self.relache_prevu = None
        self.souris_depart = None
        self.gouttes = []
        self.nb_gouttes = 0
        self.ballons = []

        self.root.bind_all("<Alt-F4>", lambda e: "break")
        self.root.protocol("WM_DELETE_WINDOW", lambda: self.quitter(1))
        self.root.bind_all("<KeyPress>", self.touche)
        self.root.bind_all("<KeyPress-Escape>", self.echap_appui)
        self.root.bind_all("<KeyRelease-Escape>", self.echap_relache)
        self.root.focus_force()
        self.root.after(30, self.boucle)

    # -- entrées
    def echap_appui(self, _):
        if self.relache_prevu:  # répétition automatique du clavier
            self.root.after_cancel(self.relache_prevu)
            self.relache_prevu = None
        if self.echap_depuis is None:
            self.echap_depuis = time.monotonic()

    def echap_relache(self, _):
        def oublier():
            self.echap_depuis = self.relache_prevu = None
        self.relache_prevu = self.root.after(100, oublier)

    def touche(self, evenement):
        if self.phase == "attente" and evenement.keysym != "Escape" and self.arme():
            self.lancer_peur()

    def arme(self):
        return time.monotonic() - self.debut > DELAI_ARMEMENT

    def quitter(self, code):
        self.code = code
        couper_son()
        self.root.destroy()

    # -- boucle principale
    def boucle(self):
        maintenant = time.monotonic()
        if self.echap_depuis and maintenant - self.echap_depuis > 2:
            self.quitter(CODE_SECOURS)
            return
        if self.phase == "attente":
            self.attendre()
        elif self.phase == "peur":
            self.animer_peur(maintenant - self.debut)
        else:
            self.animer_fete()
        self.root.after(30, self.boucle)

    def attendre(self):
        """Écran noir jusqu'à ce que la personne touche la souris ou le clavier."""
        pos = self.root.winfo_pointerxy()
        if not self.arme():
            self.souris_depart = pos
        elif math.dist(pos, self.souris_depart or pos) > 25:
            self.lancer_peur()

    # -- phase 1 : la peur
    def lancer_peur(self):
        self.phase = "peur"
        self.debut = time.monotonic()
        jouer(self.peur)

        cx, cy = self.l // 2, self.h // 2
        lp, hp = min(620, self.l - 40), min(430, self.h - 40)
        x0, y0 = cx - lp // 2, cy - hp // 2
        c = self.c
        c.create_rectangle(x0, y0, x0 + lp, y0 + hp, fill="#111", outline="#b00000", width=4, tags="popup")
        # le sourire
        c.create_oval(cx - 80, y0 + 30, cx + 80, y0 + 190, fill="#f2e6c9", outline="", tags="popup")
        for dx in (-30, 30):
            c.create_oval(cx + dx - 13, y0 + 70, cx + dx + 13, y0 + 110, fill="black", tags="popup")
        c.create_arc(cx - 60, y0 + 60, cx + 60, y0 + 170, start=200, extent=140,
                     style="arc", width=7, tags="popup")
        for dx in range(-40, 41, 16):
            c.create_line(cx + dx, y0 + 150, cx + dx, y0 + 172, width=2, tags="popup")
        c.create_text(cx, y0 + 235, text="Votre localisation a été prise.", fill="white",
                      font=("Consolas", 20, "bold"), tags="popup")
        c.create_text(cx, y0 + 280, text="Nous arrivons.", fill="#ff2020",
                      font=("Consolas", 28, "bold"), tags="popup")
        self.compteur = c.create_text(cx, y0 + 360, fill="#ff5050",
                                      font=("Consolas", 34, "bold"), tags="popup")
        # nappe de sang qui pend du haut de l'écran
        bord = [(0, -10)]
        for x in range(0, self.l + 30, 30):
            bord.append((x, random.choice((8, 12, 18, 26, 44))))
        bord.append((self.l, -10))
        for couleur, echelle in (("#3d0000", 1.25), ("#6e0505", 1.0), ("#8c0b0b", 0.5)):
            c.create_polygon(*[v for x, y in bord for v in (x, y * echelle)],
                             fill=couleur, outline="", smooth=True)
        # faux curseur tremblant (la vraie souris reste utilisable)
        self.curseur = c.create_polygon(0, 0, 0, 0, 0, 0, fill="white", outline="black")

    # -- le sang
    def nouvelle_goutte(self):
        x = random.uniform(0, self.l)
        rayon = random.uniform(4, 11)
        tete = [self.c.create_polygon(0, 0, 0, 0, 0, 0, fill=f, outline="", smooth=True)
                for f in ("#3d0000", "#7d0707")]
        reflet = self.c.create_oval(0, 0, 0, 0, fill="#d9534f", outline="")
        self.nb_gouttes += 1
        self.gouttes.append({
            "x": x, "y": 10.0, "x_trace": x, "y_trace": 10.0, "r": rayon,
            "v": random.uniform(0.6, 3.5), "pause": 0,
            "fin": random.uniform(0.25, 1.05) * self.h, "items": tete + [reflet]})

    def couler(self, g):
        c = self.c
        if g["y"] >= g["fin"]:
            return
        if g["pause"]:  # le sang accroche, s'arrête, puis repart
            g["pause"] -= 1
            return
        if random.random() < 0.012:
            g["pause"] = random.randint(8, 45)
        g["y"] += g["v"] * random.uniform(0.4, 1.5)
        g["x"] += random.uniform(-0.45, 0.45)
        x, y, r = g["x"], g["y"], g["r"]
        if y - g["y_trace"] >= 9:  # traînée irrégulière, qui reste sur l'écran
            trace = (g["x_trace"], g["y_trace"], x, y)
            largeur = r * random.uniform(1.0, 1.2)
            bord = c.create_line(*trace, fill="#3d0000", width=largeur, capstyle="round", tags="trace")
            if c.find_withtag("coeur"):  # évite l'effet "chapelet de perles"
                c.tag_lower(bord, "coeur")
            c.create_line(*trace, fill="#6e0505", width=largeur * 0.65, capstyle="round",
                          tags=("trace", "coeur"))
            c.create_line(trace[0] - largeur * 0.18, trace[1], x - largeur * 0.18, y,
                          fill="#96141a", width=1, tags="trace")
            g["x_trace"], g["y_trace"] = x, y
            if random.random() < 0.04:
                self.eclabousser(x + random.uniform(-30, 30), y)
        for item, k in zip(g["items"], (1.0, 0.72)):  # goutte en forme de larme
            a = r * k
            c.coords(item, x, y - 3.2 * a, x + 0.45 * a, y - 1.6 * a, x + a, y,
                     x + 0.7 * a, y + 0.8 * a, x, y + 1.1 * a, x - 0.7 * a, y + 0.8 * a,
                     x - a, y, x - 0.45 * a, y - 1.6 * a)
            c.tag_raise(item)
        c.coords(g["items"][2], x - 0.45 * r, y - 0.3 * r, x - 0.1 * r, y + 0.3 * r)
        c.tag_raise(g["items"][2])

    def eclabousser(self, x, y):
        for _ in range(random.randint(5, 12)):
            r = random.choice((1, 1.5, 2, 3, 5))
            px, py = x + random.gauss(0, 18), y + random.gauss(0, 14)
            self.c.create_oval(px - r, py - r, px + r, py + r * 1.2,
                               fill=random.choice(("#3d0000", "#6e0505", "#8c0b0b")),
                               outline="", tags="trace")

    def animer_peur(self, ecoule):
        if ecoule >= DUREE_PEUR:
            self.lancer_fete()
            return
        c = self.c

        if self.nb_gouttes < 55 and random.random() < 0.12:
            self.nouvelle_goutte()
        if random.random() < 0.015:  # projection sur la vitre
            self.eclabousser(random.uniform(0, self.l), random.uniform(0, self.h))
        for g in self.gouttes:
            self.couler(g)

        # compteur : descend petit à petit, arrive à quelques mètres à la fin
        reste = max(3, int(DISTANCE_DEPART * (1 - ecoule / DUREE_PEUR)))
        c.itemconfigure(self.compteur, text=f"Distance : {reste} m")
        c.tag_raise("popup")

        x = self.root.winfo_pointerx() - self.root.winfo_rootx() + random.randint(-12, 12)
        y = self.root.winfo_pointery() - self.root.winfo_rooty() + random.randint(-12, 12)
        forme = [(0, 0), (0, 22), (5, 17), (9, 26), (13, 24), (9, 16), (16, 16)]
        c.coords(self.curseur, *[v for px, py in forme for v in (x + px, y + py)])
        c.tag_raise(self.curseur)

    # -- phase 2 : la révélation
    def lancer_fete(self):
        self.phase = "fete"
        couper_son()
        jouer(self.fete)
        c = self.c
        c.delete("all")
        c.configure(bg="#fff6d5", cursor="arrow")
        self.root.configure(cursor="arrow")

        for _ in range(28):
            x, y = random.randint(40, self.l - 40), random.randint(0, self.h * 2)
            tag = f"ballon{len(self.ballons)}"
            couleur = random.choice(("#ff4d6d", "#ffb703", "#06d6a0", "#118ab2", "#9b5de5"))
            c.create_line(x, y + 40, x + 8, y + 75, x - 4, y + 110, smooth=True, fill="#666", tags=tag)
            c.create_oval(x - 32, y - 42, x + 32, y + 42, fill=couleur, outline="", tags=tag)
            c.create_oval(x - 18, y - 30, x - 6, y - 12, fill="white", outline="", tags=tag)
            self.ballons.append((tag, random.uniform(1.5, 4.0)))

        cx, cy = self.l // 2, self.h // 2
        c.create_text(cx, cy - 60, text="C'était un prank !", fill="#d6006c",
                      font=("Segoe UI", 56, "bold"), tags="devant")
        bouton = tk.Button(self.root, text="Arrêter le prank", font=("Segoe UI", 20, "bold"),
                           bg="#118ab2", fg="white", cursor="hand2", padx=30, pady=10,
                           command=lambda: self.quitter(CODE_FINI))
        c.create_window(cx, cy + 60, window=bouton, tags="devant")

    def animer_fete(self):
        for tag, vitesse in self.ballons:
            self.c.move(tag, math.sin(time.monotonic() * vitesse), -vitesse)
            if self.c.bbox(tag)[3] < 0:
                self.c.move(tag, 0, self.h + 200)
        self.c.tag_raise("devant")


def spectacle():
    with tempfile.TemporaryDirectory() as dossier:
        s = Spectacle(dossier)
        s.root.mainloop()
        couper_son()
    return s.code


# ---------------------------------------------------------------- lanceur
def popup_abandon():
    root = tk.Tk()
    root.title("Oh...")
    root.attributes("-topmost", True)
    root.resizable(False, False)
    ligne = tk.Frame(root)
    ligne.pack(padx=30, pady=(25, 10))
    normal = ("Segoe UI", 13)
    tk.Label(ligne, text="Vous n'êtes pas allé au bout du", font=normal).pack(side="left")
    tk.Label(ligne, text="prank", font=normal + ("underline",), fg="blue").pack(side="left")
    tk.Button(root, text="OK", width=10, command=root.destroy).pack(pady=(0, 20))
    root.mainloop()


def confirmer():
    root = tk.Tk()
    root.withdraw()
    oui = messagebox.askyesno(
        "Confirmation",
        "Confirmez-vous que :\n\n"
        "- vous connaissez la personne,\n"
        "- aucun travail non enregistré n'est ouvert sur ce PC,\n"
        "- la personne aime les pranks et sera d'accord avec celui-ci ?",
        default=messagebox.NO, parent=root)
    root.destroy()
    return oui


def main():
    if "--spectacle" in sys.argv:
        try:
            sys.exit(spectacle())
        except Exception:
            couper_son()
            sys.exit(CODE_ERREUR)

    if not confirmer():
        return
    commande = [sys.executable]
    if not getattr(sys, "frozen", False):
        commande.append(os.path.abspath(__file__))
    code = subprocess.call(commande + ["--spectacle"])
    if code == CODE_ERREUR:
        messagebox.showerror("Prank", "Le prank a planté.")
    elif code not in (CODE_FINI, CODE_SECOURS):
        popup_abandon()


if __name__ == "__main__":
    main()
