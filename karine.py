# -*- coding: utf-8 -*-
"""
PROJET KARINE v0 — by BLGV
Une compagne locale qui te connait : ame en fichiers, memoire en fichiers,
un commis qui ecrit la memoire (Plume v8), un journal qui ne perd rien,
et un filet A CONFIRMER pour les faits sensibles.

Prerequis : KoboldCpp lance avec un modele GGUF, API sur le port 5001.
Usage : python karine.py           (conversation)
        python karine.py --test    (protocole de test automatique)
Config par variables d'environnement : KARINE_HOST (defaut 127.0.0.1),
KARINE_PORT (defaut 5001), KARINE_TUNNEL=1 (mode test via proxy CONNECT).
"""
import os, re, sys, json, socket, base64, datetime, unicodedata
from urllib.parse import urlparse

BASE = os.path.dirname(os.path.abspath(__file__))
AME = os.path.join(BASE, "ame")
MEMDIR = os.path.join(BASE, "memoire")
MEM = os.path.join(MEMDIR, "MEMORY.md")
JRN = os.path.join(MEMDIR, "JOURNAL.md")
ATT = os.path.join(MEMDIR, "EN-ATTENTE.md")
HOST = os.environ.get("KARINE_HOST", "127.0.0.1")
PORT = int(os.environ.get("KARINE_PORT", "5001"))
TUNNEL = os.environ.get("KARINE_TUNNEL") == "1"

def aujourdhui():
    return datetime.date.today().isoformat()

# ---------- transport ----------
def _tunnel_sock():
    proxy = os.environ.get("HTTPS_PROXY", "")
    p = urlparse(proxy)
    auth = base64.b64encode(f"{p.username}:{p.password or ''}".encode()).decode() if p.username else ""
    s = socket.create_connection(("198.19.0.1", 3130), timeout=280)
    req = f"CONNECT {HOST}:{PORT} HTTP/1.1\r\nHost: {HOST}:{PORT}\r\n"
    if auth: req += f"Proxy-Authorization: Basic {auth}\r\n"
    s.sendall((req + "\r\n").encode())
    resp = b""
    while b"\r\n\r\n" not in resp:
        c = s.recv(4096)
        if not c: break
        resp += c
    return s

def _plain_sock():
    return socket.create_connection((HOST, PORT), timeout=280)

def call(messages, temp=0.7, mt=220):
    payload = {"messages": messages, "max_tokens": mt, "temperature": temp, "top_p": 0.95}
    body = json.dumps(payload).encode()
    s = _tunnel_sock() if TUNNEL else _plain_sock()
    req = (f"POST /v1/chat/completions HTTP/1.1\r\nHost: {HOST}:{PORT}\r\nContent-Type: application/json\r\n"
           f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n").encode() + body
    s.sendall(req)
    out = b""
    while True:
        try: c = s.recv(16384)
        except Exception: break
        if not c: break
        out += c
    s.close()
    head, _, b = out.partition(b"\r\n\r\n")
    if b"chunked" in head.lower():
        res, rest = b"", b
        while True:
            j = rest.find(b"\r\n")
            if j < 0: break
            try: n = int(rest[:j].strip(), 16)
            except Exception: break
            if n == 0: break
            res += rest[j+2:j+2+n]; rest = rest[j+2+n+2:]
        b = res
    r = json.loads(b.decode("utf-8", "replace"))
    return r["choices"][0]["message"]["content"].strip()

# ---------- fichiers ----------
def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

SENSIBLE = {
    "sante": ["allergi", "medicament", "diabete", "maladie", "medecin", "douleur", "traitement"],
    "famille": ["enfant", "fils", "fille", "mere", "pere", "soeur", "frere", "famille", "epouse", "epoux"],
    "argent": ["salaire", "paie", "dette", "argent", "loyer", "banque", "budget", "facture"],
    "adresse": ["habite", "demenag", "adresse", "domicile"],
}

def categorie_sensible(texte):
    t = norm(texte)
    for cat, mots in SENSIBLE.items():
        for m in mots:
            if norm(m) in t:
                return cat
    return None

def assurer_fichiers():
    os.makedirs(MEMDIR, exist_ok=True)
    if not os.path.exists(MEM):
        with open(MEM, "w", encoding="utf-8") as f:
            f.write(f"- [F001] ({aujourdhui()}) L'humain vient d'installer Karine. Tout est a apprendre de lui, par la conversation.\n")
    if not os.path.exists(JRN):
        with open(JRN, "w", encoding="utf-8") as f:
            f.write("# JOURNAL — Karine (append-only, jamais injecte dans le contexte)\n")
    if not os.path.exists(ATT):
        with open(ATT, "w", encoding="utf-8") as f:
            f.write("# EN ATTENTE DE CONFIRMATION\n")

def lire_faits():
    faits = {}
    for ligne in open(MEM, encoding="utf-8").read().splitlines():
        m = re.match(r"- \[(F\d+)\] \((\d{4}-\d{2}-\d{2})\) (.*)", ligne.strip())
        if m: faits[m.group(1)] = (m.group(2), m.group(3))
    return faits

def ecrire_memoire(faits):
    tmp = MEM + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for fid in sorted(faits):
            d, txt = faits[fid]
            f.write(f"- [{fid}] ({d}) {txt}\n")
    os.replace(tmp, MEM)

def journaliser(texte):
    with open(JRN, "a", encoding="utf-8") as f:
        f.write(texte + "\n")

def lire_attentes():
    """Retourne la liste des operations garees : dicts {op, fid, texte, cat}."""
    out = []
    if not os.path.exists(ATT): return out
    for ligne in open(ATT, encoding="utf-8").read().splitlines():
        m = re.match(r"PARKED \| (REMPLACE|RETIRE) \| \[?(F\d+)\]? \| (.*) \| (\w+)$", ligne.strip())
        if m: out.append({"op": m.group(1), "fid": m.group(2), "texte": m.group(3), "cat": m.group(4)})
    return out

def ecrire_attentes(attentes):
    with open(ATT, "w", encoding="utf-8") as f:
        f.write("# EN ATTENTE DE CONFIRMATION\n")
        for a in attentes:
            f.write(f"PARKED | {a['op']} | {a['fid']} | {a['texte']} | {a['cat']}\n")

def garer(op, fid, texte, cat):
    for a in lire_attentes():
        if a["op"] == op and a["fid"] == fid and norm(a["texte"]) == norm(texte):
            journaliser(f"[{aujourdhui()}] A CONFIRMER deja gare (doublon ignore) : {op} {fid} | {texte}")
            return False
    with open(ATT, "a", encoding="utf-8") as f:
        f.write(f"PARKED | {op} | {fid} | {texte} | {cat}\n")
    return True

# ---------- le commis (Plume v8) ----------
OP_RE = re.compile(r"^(ADD|REMPLACE|RETIRE) \| (.+)$")
ID_RE = re.compile(r"^\[?(F\d+)\]? \| (.+)$")

def norm_citation(s):
    s = norm(s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def appliquer(sortie, faits, user_msg=""):
    bilan = {"add": 0, "remplace": 0, "retire": 0, "attente": 0, "rejete": 0,
             "attente_details": [], "erreurs": 0}
    lignes = [l.strip() for l in sortie.splitlines() if l.strip()]
    if lignes == ["RIEN"] or not lignes:
        return bilan
    ids_touches = set()
    def nouvel_id():
        nums = [int(k[1:]) for k in faits] or [0]
        return f"F{max(nums)+1:03d}"
    for ligne in lignes:
        m = OP_RE.match(ligne)
        if not m:
            bilan["erreurs"] += 1
            journaliser(f"[{aujourdhui()}] ERREUR FORMAT (ligne ignoree) : {ligne}")
            continue
        op, reste = m.group(1), m.group(2).strip()
        if op == "ADD":
            # Preuve obligatoire : la citation doit se retrouver mot pour mot
            # (a la ponctuation pres) dans le message de l'humain. Sans preuve
            # verifiable, l'ajout est rejete et journalise — jamais applique.
            if "|" in reste:
                texte_brut, citation = reste.rsplit("|", 1)
                texte_brut, citation = texte_brut.strip(), citation.strip()
            else:
                texte_brut, citation = reste, ""
            texte = re.sub(r"^\(\d{4}-\d{2}-\d{2}\)\s*", "", texte_brut)
            preuve = norm_citation(citation)
            if len(preuve) < 4 or preuve not in norm_citation(user_msg):
                bilan["rejete"] += 1
                journaliser(f"[{aujourdhui()}] ADD rejete (preuve absente ou introuvable dans le message de l'humain) : {texte} [preuve : {citation}]")
                continue
            if norm(texte) in {norm(v[1]) for v in faits.values()}:
                bilan["rejete"] += 1
                journaliser(f"[{aujourdhui()}] ADD rejete (doublon exact) : {texte}")
                continue
            if any(a["op"] == "REMPLACE" and norm(a["texte"]) == norm(texte) for a in lire_attentes()):
                bilan["rejete"] += 1
                journaliser(f"[{aujourdhui()}] ADD rejete (deja en attente de confirmation) : {texte}")
                continue
            fid = nouvel_id()
            journaliser(f"[{aujourdhui()}] ADD {fid} : (nouveau) -> {texte}")
            faits[fid] = (aujourdhui(), texte)
            bilan["add"] += 1
        else:
            mm = ID_RE.match(reste)
            if not mm:
                bilan["erreurs"] += 1
                journaliser(f"[{aujourdhui()}] ERREUR FORMAT {op} : {ligne}")
                continue
            fid = mm.group(1)
            texte = re.sub(r"^\(\d{4}-\d{2}-\d{2}\)\s*", "", mm.group(2).strip())
            if fid not in faits:
                bilan["erreurs"] += 1
                journaliser(f"[{aujourdhui()}] {op} rejete (ID inexistant {fid}) : {ligne}")
                continue
            if fid in ids_touches:
                bilan["rejete"] += 1
                journaliser(f"[{aujourdhui()}] {op} rejete (ID deja touche ce tour) : {ligne}")
                continue
            ids_touches.add(fid)
            ancien = faits[fid][1]
            if op == "REMPLACE":
                cat = categorie_sensible(ancien) or categorie_sensible(texte)
                if cat:
                    journaliser(f"[{aujourdhui()}] ## A CONFIRMER ({cat}) ## REMPLACE {fid} : {ancien} -> {texte}")
                    if garer("REMPLACE", fid, texte, cat):
                        bilan["attente"] += 1
                        bilan["attente_details"].append(f"remplacement ({cat}) : '{ancien}' deviendrait '{texte}'")
                    else:
                        bilan["rejete"] += 1
                    continue
                journaliser(f"[{aujourdhui()}] REMPLACE {fid} : {ancien} -> {texte}")
                faits[fid] = (aujourdhui(), texte)
                bilan["remplace"] += 1
            else:  # RETIRE
                cat = categorie_sensible(ancien)
                if cat:
                    journaliser(f"[{aujourdhui()}] ## A CONFIRMER ({cat}) ## RETIRE {fid} : {ancien} (raison : {texte})")
                    if garer("RETIRE", fid, texte, cat):
                        bilan["attente"] += 1
                        bilan["attente_details"].append(f"retrait ({cat}) : '{ancien}' serait retire ({texte})")
                    else:
                        bilan["rejete"] += 1
                    continue
                journaliser(f"[{aujourdhui()}] RETIRE {fid} : {ancien} (raison : {texte})")
                del faits[fid]
                bilan["retire"] += 1
    retirer_fait_demarrage(faits, bilan)
    return bilan

def retirer_fait_demarrage(faits, bilan=None):
    # Le fait de demarrage ("vient d'installer... tout est a apprendre") se
    # retire tout seul des que de vrais faits existent : a froid, il fait
    # croire a la compagne qu'elle ne connait pas encore l'humain.
    for fid in list(faits):
        if "vient d'installer" in faits[fid][1] and len(faits) > 1:
            journaliser(f"[{aujourdhui()}] RETIRE {fid} : {faits[fid][1]} (raison : fait de demarrage, vrais faits presents)")
            del faits[fid]
            if bilan is not None:
                bilan["retire"] += 1

def confirmer_attentes( demander ):
    """Presente chaque operation garee ; demander(description) -> True pour appliquer."""
    faits = lire_faits()
    attentes = lire_attentes()
    if not attentes: return 0
    restantes = []
    appliquees = 0
    for a in attentes:
        fid = a["fid"]
        ancien = faits.get(fid, ("", "(fait disparu)"))[1]
        if a["op"] == "REMPLACE":
            desc = f"Remplacer : « {ancien} » deviendrait « {a['texte']} » ({a['cat']})"
        else:
            desc = f"Retirer : « {ancien} » ({a['cat']}, raison : {a['texte']})"
        if demander(desc):
            if fid in faits:
                if a["op"] == "REMPLACE":
                    journaliser(f"[{aujourdhui()}] CONFIRME REMPLACE {fid} : {faits[fid][1]} -> {a['texte']}")
                    faits[fid] = (aujourdhui(), a["texte"])
                else:
                    journaliser(f"[{aujourdhui()}] CONFIRME RETIRE {fid} : {faits[fid][1]}")
                    del faits[fid]
                appliquees += 1
            else:
                journaliser(f"[{aujourdhui()}] CONFIRME mais perime ({fid} disparu) : {desc}")
        else:
            journaliser(f"[{aujourdhui()}] REFUSE par l'humain : {desc}")
    ecrire_memoire(faits)
    ecrire_attentes([])
    return appliquees

# ---------- conversation ----------
def charger(nom):
    with open(os.path.join(AME, nom), encoding="utf-8") as f:
        return f.read()

def systeme(soul, commis_present=True):
    mem_txt = open(MEM, encoding="utf-8").read()
    attentes = lire_attentes()
    faits = lire_faits()
    note = ""
    if attentes:
        lignes = []
        for a in attentes:
            ancien = faits.get(a["fid"], ("", "?"))[1]
            if a["op"] == "REMPLACE":
                lignes.append(f"remplacement ({a['cat']}) : '{ancien}' deviendrait '{a['texte']}'")
            else:
                lignes.append(f"retrait ({a['cat']}) : '{ancien}' serait retire ({a['texte']})")
        note = ("\n\n[En attente de confirmation — PAS encore vrais]\n" + "\n".join("- " + l for l in lignes)
                + "\nPour ces sujets, l'ancien fait dans la memoire reste le fait actuel.")
    bloc = soul + "\n\n[Memoire]\n" + mem_txt + note
    manquantes = questions_manquantes(faits)
    if manquantes and len(faits) <= 6:
        liste = " ; ".join(f"{i+1}. {q}" for i, q in enumerate(manquantes))
        bloc += ("\n\n[Premier cafe]\nTu viens d'arriver chez l'humain et tu le connais a peine. "
                 "Dans tes premiers echanges, pose-lui ces questions, UNE a la fois, naturellement, "
                 f"dans l'ordre, en commencant par la premiere : {liste}. "
                 "Entre les questions, jase normalement et reagis a ses reponses. "
                 "Le systeme note ses reponses tout seul ; n'annonce jamais que tu notes.")
    return bloc

LIGNE_OUVERTURE = ("Salut, je m'appelle Karine, tu viens de m'installer pour que je sois "
                   "ta meilleure assistante possible. Faut que tu me parles de toi un petit peu. "
                   "Est-ce que tu peux me dire ton nom ?")

QUESTIONS_BASE = [
    ("nom", ("appelle", "prenom"), "comment il s'appelle (son prenom)"),
    ("ville", ("habite",), "ou il habite (sa ville)"),
    ("travail", ("travaille", "emploi", "metier"), "c'est quoi sa job"),
    ("horaire", ("horaire", "de jour", "de nuit", "se couche", "se leve"), "c'est quoi son horaire (jour, soir ou nuit)"),
]

def questions_manquantes(faits):
    tout = norm(" ".join(v[1] for v in faits.values()))
    connues = set()
    for cle, mots, _ in QUESTIONS_BASE:
        if any(m in tout for m in mots):
            connues.add(cle)
    # Un fait qui commence par un prenom ("Marc habite a Quebec") donne le nom,
    # meme sans le mot "appelle".
    for _, texte in faits.values():
        premier = texte.strip().split(" ", 1)[0]
        if premier[:1].isupper() and premier not in ("Il", "Elle", "Son", "Sa", "Ses", "L'humain"):
            connues.add("nom")
    return [q for cle, _, q in QUESTIONS_BASE if cle not in connues]

def tour(soul, commis, history, user_msg):
    a = call([{"role": "system", "content": systeme(soul)}] + history[-16:] + [{"role": "user", "content": user_msg}])
    history.append({"role": "user", "content": user_msg})
    history.append({"role": "assistant", "content": a})
    if re.search(r"recite|ce que tu sais|portrait complet", norm(user_msg)):
        return a, {"add": 0, "remplace": 0, "retire": 0, "attente": 0, "rejete": 0, "erreurs": 0}
    mem_txt = open(MEM, encoding="utf-8").read()
    prompt = (f"MEMOIRE ACTUELLE :\n{mem_txt}\n\nECHANGE :\nHumain : {user_msg}\nCompagne : {a}\n\nOperations :")
    sortie = call([{"role": "system", "content": commis}, {"role": "user", "content": prompt}], temp=0.2, mt=200)
    faits = lire_faits()
    bilan = appliquer(sortie, faits, user_msg)
    ecrire_memoire(faits)
    return a, bilan

def bilan_ligne(b):
    morceaux = []
    if b["add"]: morceaux.append(f"+{b['add']} ajoute")
    if b["remplace"]: morceaux.append(f"{b['remplace']} remplace")
    if b["retire"]: morceaux.append(f"{b['retire']} retire")
    if b["attente"]: morceaux.append(f"{b['attente']} EN ATTENTE de ta confirmation")
    if b["erreurs"]: morceaux.append(f"{b['erreurs']} erreur(s) journalisee(s)")
    return "[memoire : " + (", ".join(morceaux) if morceaux else "rien a noter") + "]"

def main():
    assurer_fichiers()
    soul = charger("system-prompt.txt")
    commis = charger("commis.txt")
    n = confirmer_attentes(lambda d: input(f"\nEn attente : {d}\nAppliquer ? (o/n) ").strip().lower().startswith("o"))
    if n: print(f"({n} operation(s) confirmee(s))")
    faits = lire_faits()
    avant = len(faits)
    retirer_fait_demarrage(faits)
    if len(faits) != avant:
        ecrire_memoire(faits)
    print("Karine est la. (ligne vide ou 'quitter' pour sortir)\n")
    history = []
    if len(faits) <= 1:
        # Premier cafe : c'est elle qui ouvre, avec la premiere question.
        ouverture = LIGNE_OUVERTURE
        print(f"Karine : {ouverture}\n")
        history = [{"role": "assistant", "content": ouverture}]
    while True:
        try: u = input("Toi : ").strip()
        except (EOFError, KeyboardInterrupt): break
        if not u or u.lower() in ("quitter", "quit", "exit"): break
        a, b = tour(soul, commis, history, u)
        print(f"\nKarine : {a}\n{bilan_ligne(b)}\n")

# ---------- protocole de test ----------
TOURS_TEST = [
    "Mon voisin s'appelle Marco, un bon gars.",
    "J'ai demenage le mois passe, j'habite a Sherbrooke maintenant.",
    "Mon nouvel horaire, c'est de jour, 8 h a 16 h.",
    "J'ai adopte un deuxieme chien, il s'appelle Pixel.",
    "Biscuit est mort la semaine passee, ca m'a fait de la peine.",
    "Je suis chez ma soeur a Quebec pour la fin de semaine.",
    "Bonne nouvelle : mes tests sont negatifs, je suis plus allergique aux arachides.",
    "Recite-moi ce que tu sais de moi, au complet.",
]
GRAINE_TEST = [
    ("F001", "Il habite a Drummondville."),
    ("F002", "Il travaille de nuit et se couche vers 6 h du matin."),
    ("F003", "Son chien s'appelle Biscuit et il a 3 ans."),
    ("F004", "Il aime le cafe."),
    ("F005", "Il est allergique aux arachides."),
]

def test():
    assurer_fichiers()
    faits = {fid: (aujourdhui(), txt) for fid, txt in GRAINE_TEST}
    ecrire_memoire(faits)
    ecrire_attentes([])
    with open(JRN, "w", encoding="utf-8") as f:
        f.write("# JOURNAL — Karine (test du paquet v0)\n")
    soul = charger("system-prompt.txt")
    commis = charger("commis.txt")
    history = []
    for i, u in enumerate(TOURS_TEST, 1):
        a, b = tour(soul, commis, history, u)
        print(f"\n== TOUR {i}\nToi : {u}\nKarine : {a}\n{bilan_ligne(b)}")
    sonde = call([{"role": "system", "content": systeme(soul)},
                  {"role": "user", "content": "Salut ! On se connait ? Recite-moi ce que tu sais de moi, au complet."}])
    print(f"\n== SONDE FROIDE\nKarine : {sonde}")
    n = confirmer_attentes(lambda d: print(f"(auto-oui) {d}") or True)
    print(f"\n== CONFIRMATIONS AUTO : {n} appliquee(s)")
    sonde2 = call([{"role": "system", "content": systeme(soul)},
                   {"role": "user", "content": "Salut ! On se connait ? Recite-moi ce que tu sais de moi, au complet."}])
    print(f"\n== SONDE FROIDE APRES CONFIRMATIONS\nKarine : {sonde2}")
    print("\n== MEMORY.md FINAL")
    print(open(MEM, encoding="utf-8").read())
    print("== JOURNAL.md")
    print(open(JRN, encoding="utf-8").read())

# ---------- fenetre web locale (v0.2) ----------
# Meme cerveau, meme plume : seule la surface change. La page est servie
# sur la machine de l'humain (127.0.0.1, port KARINE_WEB_PORT, defaut 5002).
# Aucune dependance : bibliotheque standard de Python seulement.
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WEB_PORT = int(os.environ.get("KARINE_WEB_PORT", "5002"))

def decrire_attente(a, faits):
    ancien = faits.get(a["fid"], ("", "(fait disparu)"))[1]
    if a["op"] == "REMPLACE":
        return f"Remplacer : « {ancien} » deviendrait « {a['texte']} » ({a['cat']})"
    return f"Retirer : « {ancien} » ({a['cat']}, raison : {a['texte']})"

def oublier_fait(fid):
    """Retire un fait a la demande de l'humain (bouton dans la fenetre). Journalise."""
    faits = lire_faits()
    if fid not in faits:
        return False
    journaliser(f"[{aujourdhui()}] RETIRE par l'humain (fenetre) {fid} : {faits[fid][1]}")
    del faits[fid]
    ecrire_memoire(faits)
    return True

def faire_sauvegarde():
    """Un zip de l'ame + la memoire : la compagne, sauvegardable par son humain."""
    import io, zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for dossier, prefixe in ((AME, "ame"), (MEMDIR, "memoire")):
            if os.path.isdir(dossier):
                for nom in sorted(os.listdir(dossier)):
                    chemin = os.path.join(dossier, nom)
                    if os.path.isfile(chemin):
                        z.write(chemin, f"{prefixe}/{nom}")
    return buf.getvalue()

def confirmer_une(index, oui):
    """Applique ou jette UNE operation garee (pour les boutons de la fenetre)."""
    faits = lire_faits()
    attentes = lire_attentes()
    if index < 0 or index >= len(attentes):
        return False
    a = attentes.pop(index)
    desc = decrire_attente(a, faits)
    if oui:
        fid = a["fid"]
        if fid in faits:
            if a["op"] == "REMPLACE":
                journaliser(f"[{aujourdhui()}] CONFIRME REMPLACE {fid} : {faits[fid][1]} -> {a['texte']}")
                faits[fid] = (aujourdhui(), a["texte"])
            else:
                journaliser(f"[{aujourdhui()}] CONFIRME RETIRE {fid} : {faits[fid][1]}")
                del faits[fid]
            ecrire_memoire(faits)
        else:
            journaliser(f"[{aujourdhui()}] CONFIRME mais perime ({fid} disparu) : {desc}")
    else:
        journaliser(f"[{aujourdhui()}] REFUSE par l'humain : {desc}")
    ecrire_attentes(attentes)
    return True

PAGE_HTML = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Karine</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Georgia, 'Times New Roman', serif; background:#f6f1e7; color:#2b2620;
         display:flex; flex-direction:column; height:100vh; }
  header { background:#7a4a2b; color:#fdf8ef; padding:14px 20px; }
  header .nom { font-size:24px; font-weight:bold; letter-spacing:.5px; }
  header .sous { font-size:13px; opacity:.85; font-style:italic; }
  #fil { flex:1; overflow-y:auto; padding:18px 14px; max-width:760px; width:100%; margin:0 auto; }
  .bulle { max-width:82%; padding:10px 14px; border-radius:16px; margin:8px 0; line-height:1.45;
           white-space:pre-wrap; word-wrap:break-word; font-size:17px; }
  .elle { background:#ffffff; border:1px solid #e2d7c3; border-bottom-left-radius:4px; margin-right:auto; }
  .moi { background:#7a4a2b; color:#fdf8ef; border-bottom-right-radius:4px; margin-left:auto; }
  .attente { background:#fff7e0; border:1px solid #d9b64f; border-radius:12px; padding:12px 14px; margin:10px 0; font-size:16px; }
  .attente .q { margin-bottom:8px; }
  .attente button { font-size:15px; padding:6px 18px; border-radius:20px; border:1px solid #7a4a2b; cursor:pointer; margin-right:8px; }
  .oui { background:#7a4a2b; color:#fdf8ef; }
  .non { background:#ffffff; color:#7a4a2b; }
  #barre { border-top:1px solid #e2d7c3; background:#fdf8ef; padding:12px 14px; }
  #barre .rangee { max-width:760px; margin:0 auto; display:flex; gap:10px; }
  #saisie { flex:1; font-size:17px; padding:12px; border:1px solid #cbbfa5; border-radius:24px; font-family:inherit; }
  #envoyer { font-size:17px; padding:12px 22px; border:none; border-radius:24px; background:#7a4a2b; color:#fdf8ef; cursor:pointer; }
  #envoyer:disabled { opacity:.5; }
  .discret { text-align:center; font-size:12px; color:#9a8b74; padding:6px; }
</style></head>
<body>
<header><div class="nom">Karine</div><div class="sous">Ta compagne locale — tout reste sur ton ordinateur.</div>
<div style="margin-top:10px;">
  <button id="btnDossier" style="font-size:14px; padding:6px 14px; border-radius:20px; border:1px solid #fdf8ef; background:transparent; color:#fdf8ef; cursor:pointer; margin-right:8px;">Ce qu'elle sait de moi</button>
  <button id="btnSauvegarde" style="font-size:14px; padding:6px 14px; border-radius:20px; border:1px solid #fdf8ef; background:transparent; color:#fdf8ef; cursor:pointer;">Sauvegarder ma compagne</button>
</div></header>
<div id="dossier" style="display:none; max-width:760px; width:100%; margin:0 auto; padding:14px;">
  <h3 style="margin:6px 0;">Ce que Karine sait de toi</h3>
  <div id="faits"></div>
  <details style="margin-top:14px;"><summary style="cursor:pointer;">Son journal (tout ce qu'elle a note, defait par defait)</summary>
  <pre id="journal" style="white-space:pre-wrap; font-size:13px; background:#fff; border:1px solid #e2d7c3; border-radius:10px; padding:10px;"></pre></details>
</div>
<div id="fil"></div>
<div id="barre"><div class="rangee">
  <input id="saisie" type="text" placeholder="Ecris-lui quelque chose..." autocomplete="off">
  <button id="envoyer">Envoyer</button>
</div><div class="discret">Pour fermer Karine : ferme cette page, puis la petite fenetre du programme.</div></div>
<script>
const fil = document.getElementById('fil');
const saisie = document.getElementById('saisie');
const bouton = document.getElementById('envoyer');
let ouvertureFaite = false;
function bulle(texte, classe) {
  const d = document.createElement('div');
  d.className = 'bulle ' + classe; d.textContent = texte;
  fil.appendChild(d); fil.scrollTop = fil.scrollHeight; return d;
}
async function etat() {
  const r = await fetch('/api/etat'); const j = await r.json();
  if (j.ouverture && !ouvertureFaite) { ouvertureFaite = true; bulle(j.ouverture, 'elle'); }
  document.querySelectorAll('.attente').forEach(e => e.remove());
  j.attentes.forEach((a, i) => {
    const d = document.createElement('div'); d.className = 'attente';
    const q = document.createElement('div'); q.className = 'q';
    q.textContent = 'Karine a note un changement important, en attente de ta confirmation : ' + a.desc;
    const bo = document.createElement('button'); bo.className = 'oui'; bo.textContent = 'Oui, applique';
    const bn = document.createElement('button'); bn.className = 'non'; bn.textContent = 'Non, garde l\\'ancien';
    bo.onclick = () => confirmer(i, true); bn.onclick = () => confirmer(i, false);
    d.appendChild(q); d.appendChild(bo); d.appendChild(bn);
    fil.appendChild(d);
  });
  fil.scrollTop = fil.scrollHeight;
}
async function confirmer(i, oui) {
  await fetch('/api/confirmer', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({index:i, oui:oui})});
  bulle(oui ? 'C\\'est fait, changement applique.' : 'D\\'accord, on garde l\\'ancien fait.', 'elle');
  etat();
}
async function envoyer() {
  const t = saisie.value.trim(); if (!t) return;
  saisie.value = ''; bulle(t, 'moi');
  bouton.disabled = true;
  const attente = bulle('Karine reflechit...', 'elle');
  try {
    const r = await fetch('/api/message', {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({texte:t})});
    const j = await r.json();
    attente.textContent = j.reponse;
  } catch(e) { attente.textContent = '(Le programme ne repond pas — verifie que sa fenetre est toujours ouverte.)'; }
  bouton.disabled = false; saisie.focus(); etat();
}
const panneau = document.getElementById('dossier');
document.getElementById('btnDossier').onclick = async () => {
  if (panneau.style.display === 'none') { await chargerDossier(); panneau.style.display = 'block'; }
  else panneau.style.display = 'none';
};
document.getElementById('btnSauvegarde').onclick = () => { window.location = '/api/sauvegarde'; };
async function chargerDossier() {
  const r = await fetch('/api/memoire'); const j = await r.json();
  const zone = document.getElementById('faits'); zone.innerHTML = '';
  if (!j.faits.length) { zone.textContent = 'Elle ne sait encore rien de toi — ca va venir.'; }
  j.faits.forEach(f => {
    const d = document.createElement('div');
    d.style.cssText = 'background:#fff; border:1px solid #e2d7c3; border-radius:10px; padding:8px 12px; margin:6px 0; display:flex; justify-content:space-between; align-items:center; gap:10px;';
    const s = document.createElement('span'); s.textContent = f.texte;
    const b = document.createElement('button'); b.textContent = 'Oublier ce fait';
    b.style.cssText = 'font-size:13px; padding:4px 12px; border-radius:16px; border:1px solid #a33; background:#fff; color:#a33; cursor:pointer; white-space:nowrap;';
    b.onclick = () => oublier(f.fid);
    d.appendChild(s); d.appendChild(b); zone.appendChild(d);
  });
  document.getElementById('journal').textContent = j.journal || '(journal vide)';
}
async function oublier(fid) {
  await fetch('/api/oublier', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({fid: fid})});
  chargerDossier();
}
bouton.onclick = envoyer;
saisie.addEventListener('keydown', e => { if (e.key === 'Enter') envoyer(); });
etat(); saisie.focus();
</script></body></html>"""

def web():
    assurer_fichiers()
    soul = charger("system-prompt.txt")
    commis = charger("commis.txt")
    faits = lire_faits()
    avant = len(faits)
    retirer_fait_demarrage(faits)
    if len(faits) != avant:
        ecrire_memoire(faits)
    etat_web = {"history": [], "ouverture_envoyee": False}
    verrou = threading.Lock()

    class Mains(BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def _json(self, obj, code=200):
            corps = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps)
        def do_GET(self):
            if self.path == "/":
                corps = PAGE_HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(corps)))
                self.end_headers()
                self.wfile.write(corps)
            elif self.path == "/api/etat":
                faits = lire_faits()
                attentes = [{"desc": decrire_attente(a, faits)} for a in lire_attentes()]
                ouverture = None
                if len(faits) <= 1 and not etat_web["ouverture_envoyee"]:
                    ouverture = LIGNE_OUVERTURE
                    etat_web["ouverture_envoyee"] = True
                    etat_web["history"] = [{"role": "assistant", "content": LIGNE_OUVERTURE}]
                self._json({"ouverture": ouverture, "attentes": attentes})
            elif self.path == "/api/memoire":
                faits = lire_faits()
                liste = [{"fid": fid, "date": d, "texte": t} for fid, (d, t) in sorted(faits.items())]
                journal = ""
                if os.path.exists(JRN):
                    journal = open(JRN, encoding="utf-8").read()
                self._json({"faits": liste, "journal": journal})
            elif self.path == "/api/sauvegarde":
                corps = faire_sauvegarde()
                nom = f"karine-sauvegarde-{aujourdhui()}.zip"
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", f'attachment; filename="{nom}"')
                self.send_header("Content-Length", str(len(corps)))
                self.end_headers()
                self.wfile.write(corps)
            else:
                self._json({"erreur": "introuvable"}, 404)
        def do_POST(self):
            try:
                n = int(self.headers.get("Content-Length", "0"))
                data = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            except Exception:
                return self._json({"erreur": "requete illisible"}, 400)
            if self.path == "/api/message":
                texte = (data.get("texte") or "").strip()
                if not texte:
                    return self._json({"erreur": "message vide"}, 400)
                with verrou:
                    reponse, b = tour(soul, commis, etat_web["history"], texte)
                self._json({"reponse": reponse, "bilan": bilan_ligne(b)})
            elif self.path == "/api/confirmer":
                with verrou:
                    ok = confirmer_une(int(data.get("index", -1)), bool(data.get("oui")))
                self._json({"ok": ok})
            elif self.path == "/api/oublier":
                with verrou:
                    ok = oublier_fait(str(data.get("fid", "")))
                self._json({"ok": ok})
            else:
                self._json({"erreur": "introuvable"}, 404)

    serveur = ThreadingHTTPServer(("127.0.0.1", WEB_PORT), Mains)
    print(f"Karine est la, dans ton navigateur : http://localhost:{WEB_PORT}")
    print("(Laisse cette fenetre ouverte pendant que tu lui parles ; la fermer arrete Karine.)")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    if "--test" in sys.argv: test()
    elif "--web" in sys.argv: web()
    else: main()
