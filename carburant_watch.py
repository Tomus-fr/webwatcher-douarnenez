import requests
from bs4 import BeautifulSoup
import time
import json

# Ton token Expo récupéré dans l'app Expo Go
EXPO_PUSH_TOKEN = "ExponentPushToken[ZYNcU8Mjtm0GSaPNv2C9Tj]"

# URL à surveiller
URL = URL = "https://www.prix-carburants.gouv.fr/listes/ville-douarnenez-29100"
  # Finistère

# Fichier pour stocker le dernier prix
SAVE_FILE = "dernier_prix.json"

def get_douarnenez_price():
    """Scrape le prix moyen de Douarnenez sur prix-carburants.gouv.fr"""
    response = requests.get(URL, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    villes = soup.find_all("td", class_="pdv-nom")

    for v in villes:
        if "DOUARNENEZ" in v.text.upper():
            ligne = v.parent
            prix = ligne.find_all("td")[2].text.strip()
            return prix

    return None

def envoyer_notification(titre, message):
    """Envoie une notification vers ton téléphone via Expo"""
    data = {
        "to": EXPO_PUSH_TOKEN,
        "sound": "default",
        "title": titre,
        "body": message
    }
    response = requests.post("https://exp.host/--/api/v2/push/send", json=data)
    print("Réponse Expo:", response.text)

def surveiller():
    """Boucle infinie toutes les 10 minutes"""
    try:
        with open(SAVE_FILE, "r") as f:
            dernier_prix = json.load(f)["prix"]
    except FileNotFoundError:
        dernier_prix = None

    while True:
        try:
            prix_actuel = get_douarnenez_price()
            print("⛽ Prix actuel à Douarnenez:", prix_actuel)

            if prix_actuel and prix_actuel != dernier_prix:
                print("🔔 Changement détecté !")
                envoyer_notification(
                    "⛽ Changement de prix à Douarnenez",
                    f"Nouveau prix : {prix_actuel}"
                )
                with open(SAVE_FILE, "w") as f:
                    json.dump({"prix": prix_actuel}, f)
                dernier_prix = prix_actuel

            else:
                print("Aucun changement détecté.")
        except Exception as e:
            print("Erreur:", e)

        print("⏳ Nouvelle vérification dans 10 minutes...\n")
        time.sleep(600)

if __name__ == "__main__":
    surveiller()
