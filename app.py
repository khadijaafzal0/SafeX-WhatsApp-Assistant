from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

import config
from database import init_db
from whatsapp.twilio_api import whatsapp_bp
from admin.routes import admin_bp

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# We sit behind a reverse proxy (ngrok locally, Railway in production).
# Without this, request.url reports "http" even when the real request was
# "https", which breaks Twilio's signature validation.
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Create SQLite tables on first run (safe to call every startup)
init_db()

app.register_blueprint(whatsapp_bp)
app.register_blueprint(admin_bp)


@app.route("/")
def home():
    return "SafeX WhatsApp Chatbot is Running!"


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )