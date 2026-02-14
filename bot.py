import requests
import time
import json
import os

# ========================== CONFIGURATION ==========================
ID_INSTANCE = "7103497791"
API_HOST = "https://7103.api.greenapi.com"
API_TOKEN = "c0054cffc1de40fba8e884b354fbbcadfceea220896e4cfc89"  # <-- Remplacez par votre apiTokenInstance

# ========================== ENDPOINTS ==============================
URL_LAST_INCOMING = f"{API_HOST}/waInstance{ID_INSTANCE}/lastIncomingMessages/{API_TOKEN}"
URL_SEND_MESSAGE = f"{API_HOST}/waInstance{ID_INSTANCE}/sendMessage/{API_TOKEN}"

# ========================== ÉTAT ===================================
FICHIER_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "messages_traites.json")


def charger_messages_traites():
    """Charge les IDs des messages déjà traités depuis le fichier JSON."""
    if os.path.exists(FICHIER_CACHE):
        try:
            with open(FICHIER_CACHE, "r") as f:
                return set(json.load(f))
        except (json.JSONDecodeError, IOError):
            return set()
    return set()


def sauvegarder_messages_traites(ids):
    """Sauvegarde les IDs des messages traités dans le fichier JSON."""
    try:
        with open(FICHIER_CACHE, "w") as f:
            json.dump(list(ids), f)
    except IOError as e:
        print(f"[ERREUR CACHE] {e}")


messages_traites = charger_messages_traites()


def recuperer_messages():
    """Récupère les messages reçus dans les dernières 10 secondes via POST."""
    try:
        # Utiliser un délai court pour éviter de traiter trop de vieux messages
        payload = {"minutes": 1}  # L'API n'accepte que minutes, on filtre après
        response = requests.post(URL_LAST_INCOMING, json=payload)
        print(f"[GET MESSAGES] Status: {response.status_code}")

        if response.status_code != 200:
            print(f"[ERREUR] {response.text}")
            return []

        return response.json()

    except requests.exceptions.RequestException as e:
        print(f"[ERREUR RÉSEAU] {e}")
        return []


def envoyer_reponse(chat_id):
    """Envoie la réponse automatique 'Bien reçu ✅' au chat_id donné."""
    payload = {
        "chatId": chat_id,
        "message": "Bien reçu ✅"
    }
    try:
        response = requests.post(URL_SEND_MESSAGE, json=payload)
        print(f"[SEND] Status: {response.status_code} -> {chat_id}")

        if response.status_code != 200:
            print(f"[ERREUR ENVOI] {response.text}")

    except requests.exceptions.RequestException as e:
        print(f"[ERREUR RÉSEAU ENVOI] {e}")


def traiter_messages(messages, max_reponses=5):
    """Traite chaque message : vérifie le doublon, répond, affiche le log."""
    compteur_reponses = 0
    
    for msg in messages:
        id_message = msg.get("idMessage")
        chat_id = msg.get("chatId", "")
        type_message = msg.get("typeMessage", "")
        texte = ""

        # Extraire le texte selon le type de message
        if type_message == "textMessage":
            texte = msg.get("textMessage", "")
        elif type_message == "extendedTextMessage":
            extended = msg.get("extendedTextMessageData", {})
            texte = extended.get("text", "")
        else:
            texte = f"[{type_message}]"

        # Ignorer les messages sortants (envoyés par nous)
        if msg.get("type") == "outgoing":
            continue

        # Vérifier si le message a déjà été traité
        if id_message in messages_traites:
            continue

        # Marquer comme traité et sauvegarder
        messages_traites.add(id_message)
        sauvegarder_messages_traites(messages_traites)

        # Log
        print(f"[MESSAGE] De: {chat_id} | Texte: {texte}")

        # Répondre (avec limite)
        if compteur_reponses < max_reponses:
            envoyer_reponse(chat_id)
            compteur_reponses += 1
        else:
            print(f"[LIMITE] Maximum de {max_reponses} réponses atteint. Message ignoré.")
            break


def nettoyer_cache():
    """Limite la taille du cache pour éviter une consommation mémoire infinie."""
    if len(messages_traites) > 5000:
        # Garder seulement les 1000 plus récents
        recents = list(messages_traites)[-1000:]
        messages_traites.clear()
        messages_traites.update(recents)
        sauvegarder_messages_traites(messages_traites)
        print("[CACHE] Nettoyage du cache (gardé les 1000 derniers).")


def main():
    print("=" * 55)
    print("   BOT WHATSAPP - GREEN API")
    print(f"   Instance : {ID_INSTANCE}")
    print("   Réponse auto : Bien reçu ✅")
    print("   Mode : Exécution unique (max 5 réponses)")
    print("=" * 55)

    if API_TOKEN == "VOTRE_TOKEN_ICI":
        print("\n⚠️  ATTENTION : Remplacez API_TOKEN par votre vrai token !")
        print("   Arrêt du bot.\n")
        return

    # Exécution unique : récupérer et traiter les messages une seule fois
    try:
        messages = recuperer_messages()

        if messages:
            print(f"[INFO] {len(messages)} message(s) trouvé(s)")
            traiter_messages(messages)
        else:
            print("[INFO] Aucun nouveau message dans la dernière minute.")

        nettoyer_cache()

    except Exception as e:
        print(f"[ERREUR GÉNÉRALE] {e}")

    print("\n[INFO] Bot terminé.")


if __name__ == "__main__":
    main()
