from flask import Flask, request, jsonify
import requests
from datetime import datetime
from openai import OpenAI

# ========================== CONFIGURATION ==========================
# Green API - Remplacez par vos vraies valeurs
ID_INSTANCE = "VOTRE_ID_INSTANCE"
API_HOST = "https://VOTRE_ID.api.greenapi.com"
API_TOKEN = "VOTRE_API_TOKEN"

# OpenAI - Remplacez par votre vraie clé
OPENAI_API_KEY = "VOTRE_CLE_OPENAI"
client = OpenAI(api_key=OPENAI_API_KEY)

# ========================== ENDPOINTS ===============================
URL_SEND_MESSAGE = f"{API_HOST}/waInstance{ID_INSTANCE}/sendMessage/{API_TOKEN}"

# ========================== ANTI-DOUBLON ============================
messages_traites = set()

# ========================== FLASK APP ===============================
app = Flask(__name__)


def log(msg):
    """Affiche un log horodaté dans le terminal."""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def demander_chatgpt(question):
    """Envoie une question à ChatGPT et retourne la réponse."""
    try:
        log(f"🤖 Envoi à ChatGPT: {question[:100]}...")
        
        response = client.chat.completions.create(
            model="gpt-4o",  # Dernier modèle GPT-4o
            messages=[
                {"role": "system", "content": "Tu es un assistant WhatsApp intelligent et amical. Réponds de manière concise et utile en français."},
                {"role": "user", "content": question}
            ],
            max_tokens=800,
            temperature=0.7
        )
        
        reponse = response.choices[0].message.content.strip()
        log(f"✅ Réponse ChatGPT: {reponse[:100]}...")
        return reponse
        
    except Exception as e:
        log(f"❌ Erreur ChatGPT: {e}")
        return "Désolé, je n'ai pas pu traiter votre demande. Réessayez plus tard."


def envoyer_message(chat_id, texte):
    """Envoie un message via Green API sendMessage."""
    payload = {
        "chatId": chat_id,
        "message": texte
    }
    try:
        response = requests.post(URL_SEND_MESSAGE, json=payload, timeout=10)
        if response.status_code == 200:
            log(f"✅ Message envoyé à {chat_id}")
            return True
        else:
            log(f"❌ Erreur envoi ({response.status_code}): {response.text}")
            return False
    except Exception as e:
        log(f"❌ Erreur réseau: {e}")
        return False


def extraire_texte(body):
    """Extrait le texte du message depuis le payload du webhook."""
    message_data = body.get("messageData", {})
    type_message = message_data.get("typeMessage", "")

    if type_message == "textMessage":
        return message_data.get("textMessageData", {}).get("textMessage", "")
    elif type_message == "extendedTextMessage":
        return message_data.get("extendedTextMessageData", {}).get("text", "")
    else:
        return None


@app.route("/webhook", methods=["POST"])
def webhook():
    """Reçoit les webhooks de Green API."""
    log("=" * 60)
    log("🔔 WEBHOOK REÇU DE GREEN API")
    
    body = request.get_json(silent=True)

    if not body:
        log("⚠️  Body vide")
        return jsonify({"status": "empty"}), 200

    type_webhook = body.get("typeWebhook", "")
    log(f"📩 Type webhook: {type_webhook}")

    # Traiter uniquement les messages entrants
    if type_webhook != "incomingMessageReceived":
        log(f"⏭️  Ignoré (type: {type_webhook})")
        return jsonify({"status": "ignored"}), 200

    # Extraire les infos du message
    id_message = body.get("idMessage", "")
    sender = body.get("senderData", {})
    chat_id = sender.get("chatId", "")
    sender_name = sender.get("senderName", "Inconnu")
    texte = extraire_texte(body)

    if not texte:
        log("⏭️  Message non-texte ignoré")
        return jsonify({"status": "ignored"}), 200

    log(f"💬 Message de {sender_name} ({chat_id})")
    log(f"📝 Texte: {texte}")

    # Anti-doublon
    if id_message in messages_traites:
        log(f"🔁 Doublon ignoré: {id_message}")
        return jsonify({"status": "duplicate"}), 200

    # Marquer comme traité
    messages_traites.add(id_message)

    # Nettoyer le cache si trop gros
    if len(messages_traites) > 10000:
        messages_traites.clear()
        log("🧹 Cache nettoyé")

    # Demander à ChatGPT
    reponse_chatgpt = demander_chatgpt(texte)

    # Envoyer la réponse
    envoyer_message(chat_id, reponse_chatgpt)

    log("=" * 60)
    return jsonify({"status": "ok"}), 200


@app.route("/", methods=["GET"])
def index():
    """Page d'accueil pour vérifier que le serveur tourne."""
    return "🤖 WhatsApp ChatGPT Bot actif", 200


@app.route("/test", methods=["GET"])
def test():
    """Endpoint de test pour vérifier la connexion ChatGPT."""
    try:
        reponse = demander_chatgpt("Dis bonjour")
        return jsonify({"status": "ok", "response": reponse}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🤖 CHATBOT WHATSAPP + CHATGPT")
    print(f"📱 Instance WhatsApp: {ID_INSTANCE}")
    print("🧠 IA: ChatGPT (OpenAI)")
    print("🌐 Serveur Flask sur http://0.0.0.0:5000")
    print("📡 Endpoint webhook: POST /webhook")
    print("🧪 Test ChatGPT: GET /test")
    print("=" * 60 + "\n")

    app.run(host="0.0.0.0", port=5000, debug=False)
