import requests
import json
import os
from datetime import datetime

# ========================== CONFIGURATION ==========================
ID_INSTANCE = "7103497791"
API_HOST = "https://7103.api.greenapi.com"
API_TOKEN = "c0054cffc1de40fba8e884b354fbbcadfceea220896e4cfc89"

# ========================== ENDPOINTS ==============================
URL_LAST_INCOMING = f"{API_HOST}/waInstance{ID_INSTANCE}/lastIncomingMessages/{API_TOKEN}"
URL_SEND_MESSAGE = f"{API_HOST}/waInstance{ID_INSTANCE}/sendMessage/{API_TOKEN}"

# ========================== CACHE ===================================
CACHE_FILE = os.path.join(os.path.dirname(__file__), "processed_messages.json")


def load_cache():
    """Charge les IDs des messages déjà traités."""
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return set(json.load(f))
        except:
            return set()
    return set()


def save_cache(cache):
    """Sauvegarde les IDs traités."""
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(list(cache), f)


def get_new_messages():
    """Récupère les nouveaux messages."""
    try:
        response = requests.post(URL_LAST_INCOMING, json={"minutes": 1}, timeout=10)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Erreur API: {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Erreur réseau: {e}")
        return []


def extract_text(msg):
    """Extrait le texte d'un message selon son type."""
    msg_type = msg.get("typeMessage", "")
    
    if msg_type == "textMessage":
        return msg.get("textMessage", "")
    elif msg_type == "extendedTextMessage":
        return msg.get("extendedTextMessageData", {}).get("text", "")
    else:
        return f"[{msg_type}]"


def generate_response(text):
    """Génère une réponse intelligente basée sur le message reçu."""
    text_lower = text.lower()
    
    # Réponses intelligentes
    if any(word in text_lower for word in ["bonjour", "salut", "hello", "hi", "hey"]):
        return "Bonjour ! Comment puis-je vous aider ? 😊"
    
    elif any(word in text_lower for word in ["merci", "thanks", "thank you"]):
        return "De rien ! Je suis là pour vous aider 🙏"
    
    elif any(word in text_lower for word in ["comment", "ça va", "how are you"]):
        return "Je vais très bien, merci ! Et vous ? 😊"
    
    elif any(word in text_lower for word in ["aide", "help", "besoin"]):
        return "Je suis votre assistant WhatsApp. Posez-moi vos questions ! 💬"
    
    elif "?" in text:
        return "Bonne question ! Laissez-moi y réfléchir... 🤔"
    
    else:
        return "Message bien reçu ✅"


def send_message(chat_id, message):
    """Envoie un message à un chat."""
    try:
        payload = {
            "chatId": chat_id,
            "message": message
        }
        response = requests.post(URL_SEND_MESSAGE, json=payload, timeout=10)
        
        if response.status_code == 200:
            print(f"✅ Envoyé à {chat_id}")
            return True
        else:
            print(f"❌ Échec envoi: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erreur envoi: {e}")
        return False


def main():
    print("\n" + "="*60)
    print("🤖 CHATBOT WHATSAPP INTELLIGENT")
    print(f"📱 Instance: {ID_INSTANCE}")
    print(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60 + "\n")
    
    # Charger le cache
    cache = load_cache()
    print(f"📦 {len(cache)} messages déjà traités en cache\n")
    
    # Récupérer les messages
    messages = get_new_messages()
    
    if not messages:
        print("📭 Aucun nouveau message\n")
        return
    
    print(f"📬 {len(messages)} messages récupérés\n")
    
    # Traiter les nouveaux messages
    new_count = 0
    
    for msg in messages:
        msg_id = msg.get("idMessage")
        chat_id = msg.get("chatId", "")
        msg_type = msg.get("type", "")
        
        # Ignorer les messages sortants
        if msg_type == "outgoing":
            continue
        
        # Ignorer les doublons
        if msg_id in cache:
            continue
        
        # Extraire le texte
        text = extract_text(msg)
        
        # Afficher le message
        print(f"💬 De: {chat_id}")
        print(f"   Message: {text[:100]}...")
        
        # Générer et envoyer la réponse
        response = generate_response(text)
        print(f"   Réponse: {response}")
        
        if send_message(chat_id, response):
            # Marquer comme traité
            cache.add(msg_id)
            save_cache(cache)
            new_count += 1
        
        print()
    
    print(f"✨ {new_count} nouveau(x) message(s) traité(s)")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
