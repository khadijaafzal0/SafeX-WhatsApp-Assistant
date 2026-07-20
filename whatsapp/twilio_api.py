from flask import Blueprint, request, abort
from twilio.twiml.messaging_response import MessagingResponse
from twilio.request_validator import RequestValidator

import config
from chatbot.chatbot import SafeXChatbot
from chatbot.human_handover import HumanHandover
from repository import get_or_create_user, log_message

whatsapp_bp = Blueprint("whatsapp", __name__)

# ----------------------------------------
# Initialize Chatbot (loaded once at startup)
# ----------------------------------------

bot = SafeXChatbot(
    faq_path="data1/faq/SafeX_FAQ.xlsx",
    website_folder="data1/clean",
    vector_db_path="vector_store"
)

handover = HumanHandover()
validator = RequestValidator(config.TWILIO_AUTH_TOKEN or "")

AGENT_KEYWORDS = {"agent", "human", "representative", "talk to someone", "support"}


def _is_valid_twilio_request(req):
    """Verifies the request actually came from Twilio, not a spoofed source."""
    if not config.VERIFY_TWILIO_SIGNATURE:
        return True

    signature = req.headers.get("X-Twilio-Signature", "")
    url = req.url
    is_valid = validator.validate(url, req.form, signature)

    if not is_valid:
        # Temporary diagnostics -- remove once webhook is confirmed working.
        print("\n--- TWILIO SIGNATURE DEBUG ---")
        print("URL Flask sees:      ", url)
        print("X-Twilio-Signature:  ", signature or "(missing header)")
        print("Auth token loaded:   ", bool(config.TWILIO_AUTH_TOKEN))
        print("X-Forwarded-Proto:   ", req.headers.get("X-Forwarded-Proto", "(not sent)"))
        print("X-Forwarded-Host:    ", req.headers.get("X-Forwarded-Host", "(not sent)"))
        print("--------------------------------\n")

    return is_valid


# ----------------------------------------
# WhatsApp Webhook
# ----------------------------------------

@whatsapp_bp.route("/webhook", methods=["POST"])
def whatsapp_webhook():

    if not _is_valid_twilio_request(request):
        abort(403)

    incoming_msg = request.form.get("Body", "").strip()
    from_number = request.form.get("From", "").replace("whatsapp:", "")
    profile_name = request.form.get("ProfileName", None)

    print("\n" + "=" * 50)
    print("From:", from_number, "| Message:", incoming_msg)

    user_id = get_or_create_user(from_number, name=profile_name)
    log_message(user_id, sender="user", body=incoming_msg)

    try:
        # Explicit request for a human agent skips the AI entirely
        if incoming_msg.lower().strip() in AGENT_KEYWORDS:
            final_response = handover.check(
                "human representative requested",
                user_id=user_id,
                last_user_message=incoming_msg,
            )
        else:
            response = bot.ask(incoming_msg)
            print("Bot Response:", response)

            final_response = handover.check(
                response,
                user_id=user_id,
                last_user_message=incoming_msg,
            )

        print("Final Response:", final_response)

    except Exception as e:
        print("ERROR:", e)
        final_response = "Sorry, something went wrong. Our team has been notified."

    log_message(user_id, sender="bot", body=final_response)

    twilio_response = MessagingResponse()
    twilio_response.message(final_response)

    print("=" * 50 + "\n")
    return str(twilio_response)