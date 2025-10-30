# carburant_watch_api.py
import requests
import time
import json
import hashlib

# ========== CONFIG ==========
EXPO_PUSH_TOKEN = "ExponentPushToken[ZYNcU8Mjtm0GSaPNv2C9Tj]"  # <-- remplace par ton token
SAVE_FILE = "dernier_prix_api.json"
CHECK_INTERVAL = 60 * 10  # 10 minutes
COMMUNE = "DOUARNENEZ"    # nom de la commune en majuscules ou minuscule
CP = "29100"               # code postal (douarnenez -> 29100)
# ---------------------------

# Endpoint API (dataset officiel - flux instantané)
# Nous utilisons l'API records (Socrata/Data API compatible)
API_ENDPOINT = "https://data.economie.gouv.fr/api/records/1.0/search/"

# dataset identifier (officiel)
DATASET = "prix-des-carburants-en-france-flux-instantane-v2"

def query_commune(commune=None, code_postal=None, rows=100):
    """Interroge l'API pour récupérer les points de vente de la commune / code postal."""
    params = {
        "dataset": DATASET,
        "rows": rows,
        # on recherche texte libre pour attraper Douarnenez ; on affiné ensuite côté code
        "q": commune or code_postal or ""
    }
    r = requests.get(API_ENDPOINT, params=params, timeout=15)
    r.raise_for_status()
    return r.json()

def extract_prices_from_record(rec):
    """Extrait un dictionnaire de prix depuis un record (robuste : trouve les champs contenant 'prix')."""
    fields = rec.get("fields", {})
    # On collecte tout ce qui semble être un prix (clés contenant 'prix' ou carburant)
    prix = {}
    for k, v in fields.items():
        kl = k.lower()
        if kl.startswith("prix_") or "prix" in kl or kl in ("gazole","sp95","sp98","e10","e85","gpl"):
            try:
                # convertir en string propre
                prix[k] = v
            except Exception:
                prix[k] = str(v)
    # ajoute des infos lisibles
    prix["_id"] = rec.get("recordid")
    prix["_adresse"] = fields.get("adresse", fields.get("adresse_complete", ""))
    prix["_nom"] = fields.get("nom", fields.get("nom_enseigne", fields.get("enseigne", "")))
    prix["_ville"] = fields.get("ville", fields.get("nom_commune", ""))
    prix["_cp"] = fields.get("code_postal", fields.get("code_postal_commune", ""))
    prix["_maj"] = fields.get("maj")
    return prix

def find_records_for_douarnenez():
    """Récupère records et filtre pour Douarnenez (code postal 29100 ou nom commune)."""
    data = query_commune(COMMUNE, CP, rows=500)
    records = data.get("records", [])
    matches = []
    for rec in records:
        fields = rec.get("fields", {})
        ville = str(fields.get("ville") or fields.get("nom_commune") or "").upper()
        cp = str(fields.get("code_postal") or fields.get("code_postal_commune") or "")
        if (COMMUNE.upper() in ville) or (cp == CP):
            matches.append(rec)
    return matches

def build_summary_from_matches(matches):
    """Construit un texte résumé (tri par nom) contenant prix essentiels."""
    lines = []
    for rec in matches:
        p = extract_prices_from_record(rec)
        name = p.get("_nom") or p.get("_adresse") or p.get("_id")
        # choisissons des champs courants si présents (prix_gazole, prix_sp95, prix_sp98, prix_e10, prix_e85)
        parts = []
        for key in ("prix_gazole", "prix_sp95", "prix_sp98", "prix_sp95_e10", "prix_e10", "prix_e85"):
            if key in p and p[key] not in (None, ""):
                parts.append(f"{key.replace('prix_','').upper()}: {p[key]}")
        # si aucun champ standard trouvé, on récupère toutes les clés prix_*
        if not parts:
            for k, v in p.items():
                if k.startswith("prix_"):
                    parts.append(f"{k}: {v}")
        lines.append(f"{name} → " + (", ".join(parts) if parts else "pas de prix"))
    return "\n".join(lines)

def send_expo_notification(title, body):
    payload = {
        "to": EXPO_PUSH_TOKEN,
        "sound": "default",
        "title": title,
        "body": body,
    }
    r = requests.post("https://exp.host/--/api/v2/push/send", json=payload, timeout=10)
    try:
        print("Réponse Expo:", r.json())
    except Exception:
        print("Réponse brute Expo:", r.text)

def load_last_hash():
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("hash")
    except Exception:
        return None

def save_last_hash(h):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump({"hash": h}, f)

def surveiller():
    last_hash = load_last_hash()
    while True:
        try:
            matches = find_records_for_douarnenez()
            if not matches:
                print("Aucun point de vente trouvé pour Douarnenez (29100).")
            summary = build_summary_from_matches(matches)
            # on calcule un hash sur le résumé
            new_hash = hashlib.sha256(summary.encode("utf-8")).hexdigest()
            print("Résumé récupéré (premières 400 chars):")
            print(summary[:400])
            if last_hash and new_hash != last_hash:
                print("🔔 Changement détecté !")
                send_expo_notification("⛽ Prix carburant Douarnenez", "Un changement de prix a été détecté. Consulte l'app.")
            else:
                print("Aucun changement détecté.")
            last_hash = new_hash
            save_last_hash(new_hash)
        except Exception as e:
            print("Erreur durant la vérification :", e)
        print("Attente", CHECK_INTERVAL, "secondes...\n")
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    if EXPO_PUSH_TOKEN.startswith("ExponentPushToken[") is False:
        print("⚠️ Rappelle-toi de mettre ton token Expo dans EXPO_PUSH_TOKEN.")
    surveiller()
