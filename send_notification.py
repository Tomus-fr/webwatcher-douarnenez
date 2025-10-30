import requests

# 🔔 Remplace ici ton token Expo
expo_push_token = "ExponentPushToken[ZYNcU8Mjtm0GSaPNv2C9Tj]"

# Message à envoyer
message = {
    "to": expo_push_token,
    "sound": "default",
    "title": "⛽ WebWatcher",
    "body": "Test réussi ! Tu reçois bien les notifications 🎉",
}

# Envoi via l'API Expo
response = requests.post(
    "https://exp.host/--/api/v2/push/send",
    json=message
)

print("✅ Notification envoyée !")
print("Réponse :", response.json())
