# 🤖 WhatsApp ChatGPT Bot

Bot WhatsApp intelligent utilisant l'API ChatGPT (GPT-4o) via Green API et Flask webhooks.

## 🚀 Fonctionnalités

- ✅ Réponses intelligentes via ChatGPT GPT-4o
- ✅ Webhooks Flask (pas de polling)
- ✅ Anti-doublon automatique
- ✅ Logs détaillés en temps réel
- ✅ Aucun spam, réponse unique par message

## 📋 Prérequis

- Python 3.8+
- Compte Green API (https://green-api.com)
- Clé API OpenAI (https://platform.openai.com)
- ngrok (pour exposer le webhook)

## 🔧 Installation

1. **Cloner le projet**
```bash
git clone https://github.com/koumen222/chatbot.git
cd chatbot
```

2. **Installer les dépendances**
```bash
pip install flask requests openai
```

3. **Configurer les clés API**

Ouvrez `webhook_bot.py` ou `chatgpt_bot.py` et remplacez :
- `VOTRE_ID_INSTANCE` → votre ID d'instance Green API
- `VOTRE_API_TOKEN` → votre token Green API
- `VOTRE_CLE_OPENAI` → votre clé API OpenAI

## 🎯 Utilisation

### 1. Lancer le serveur

```bash
python webhook_bot.py
```

Le serveur démarre sur `http://0.0.0.0:5000`

### 2. Exposer avec ngrok

Dans un autre terminal :
```bash
ngrok http 5000
```

Copiez l'URL publique (ex: `https://xxxx.ngrok-free.app`)

### 3. Configurer le webhook Green API

1. Allez sur https://console.green-api.com
2. Configurez l'URL webhook : `https://xxxx.ngrok-free.app/webhook`
3. Activez "Receive webhooks on incoming messages"

### 4. Tester

Envoyez un message WhatsApp au numéro de votre instance Green API. Le bot répondra automatiquement avec ChatGPT !

## 📁 Fichiers

- `webhook_bot.py` - Bot principal avec GPT-3.5-turbo
- `chatgpt_bot.py` - Bot avec GPT-4o (plus intelligent)
- `bot.py` - Version avec polling (déconseillée)
- `chatbot.py` - Version simple sans IA

## 🔒 Sécurité

**Important** : Ne commitez jamais vos clés API sur GitHub. Utilisez des variables d'environnement ou un fichier `.env` (déjà dans `.gitignore`).

## 📝 Logs

Le bot affiche en temps réel :
- 🔔 Webhooks reçus
- 💬 Messages des utilisateurs
- 🤖 Questions envoyées à ChatGPT
- ✅ Réponses générées
- 📤 Confirmations d'envoi

## 🛠️ Modèles disponibles

- `gpt-3.5-turbo` - Rapide et économique
- `gpt-4o` - Plus intelligent et précis (recommandé)

## 📞 Support

Pour toute question, ouvrez une issue sur GitHub.

## 📄 Licence

MIT
