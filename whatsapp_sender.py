<<<<<<< HEAD
import json
import logging
import os
import re
import urllib.error
import urllib.request

logger = logging.getLogger("whatsapp")


def _normalize_phone(raw):
    """Sirf digits rakhta hai. Country code zaroori hai (jaise 923001234567)."""
    digits = re.sub(r"\D", "", raw or "")
    if not digits:
        return None
    if digits.startswith("0"):
        # Local number (03001234567) ka country code tay nahi kar sakte, is liye skip karte hain
        logger.warning("WhatsApp: phone '%s' mein country code nahi hai, message skip.", raw)
        return None
    return digits


def send_order_confirmation(phone, customer_name, order_id, product, quantity, total):
    """Order confirmation WhatsApp template bhejta hai. Kabhi exception nahi phenkta.

    Return: True agar message bhej diya gaya, warna False.
    """
    token = os.getenv("WHATSAPP_ACCESS_TOKEN")
    phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    template_name = os.getenv("WHATSAPP_TEMPLATE_NAME")
    if not (token and phone_number_id and template_name):
        logger.info("WhatsApp settings set nahi hain, confirmation skip.")
        return False

    to = _normalize_phone(phone)
    if not to:
        logger.info("Customer '%s' ka phone nahi hai, WhatsApp skip.", customer_name)
        return False

    api_version = os.getenv("WHATSAPP_API_VERSION", "v21.0")
    lang = os.getenv("WHATSAPP_TEMPLATE_LANG", "en")
    # Template ke placeholders ka order: {{1}} naam, {{2}} order no, {{3}} dish, {{4}} quantity, {{5}} total
    params = [customer_name, str(order_id), product, str(quantity), f"{total:.2f}"]
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": lang},
            "components": [{
                "type": "body",
                "parameters": [{"type": "text", "text": p} for p in params],
            }],
        },
    }
    url = f"https://graph.facebook.com/{api_version}/{phone_number_id}/messages"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = json.loads(resp.read().decode("utf-8") or "{}")
        msg_id = (body.get("messages") or [{}])[0].get("id")
        logger.info("WhatsApp confirmation sent to %s for order #%s (id=%s)", to, order_id, msg_id)
        return True
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        logger.error("WhatsApp send failed (HTTP %s): %s", exc.code, detail)
    except Exception as exc:  # network ya kuch aur
        logger.error("WhatsApp send failed: %s", exc)
=======
import json
import logging
import os
import re
import urllib.error
import urllib.request

logger = logging.getLogger("whatsapp")


def _normalize_phone(raw):
    """Sirf digits rakhta hai. Country code zaroori hai (jaise 923001234567)."""
    digits = re.sub(r"\D", "", raw or "")
    if not digits:
        return None
    if digits.startswith("0"):
        # Local number (03001234567) ka country code tay nahi kar sakte, is liye skip karte hain
        logger.warning("WhatsApp: phone '%s' mein country code nahi hai, message skip.", raw)
        return None
    return digits


def send_order_confirmation(phone, customer_name, order_id, product, quantity, total):
    """Order confirmation WhatsApp template bhejta hai. Kabhi exception nahi phenkta.

    Return: True agar message bhej diya gaya, warna False.
    """
    token = os.getenv("WHATSAPP_ACCESS_TOKEN")
    phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    template_name = os.getenv("WHATSAPP_TEMPLATE_NAME")
    if not (token and phone_number_id and template_name):
        logger.info("WhatsApp settings set nahi hain, confirmation skip.")
        return False

    to = _normalize_phone(phone)
    if not to:
        logger.info("Customer '%s' ka phone nahi hai, WhatsApp skip.", customer_name)
        return False

    api_version = os.getenv("WHATSAPP_API_VERSION", "v21.0")
    lang = os.getenv("WHATSAPP_TEMPLATE_LANG", "en")
    # Template ke placeholders ka order: {{1}} naam, {{2}} order no, {{3}} dish, {{4}} quantity, {{5}} total
    params = [customer_name, str(order_id), product, str(quantity), f"{total:.2f}"]
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": lang},
            "components": [{
                "type": "body",
                "parameters": [{"type": "text", "text": p} for p in params],
            }],
        },
    }
    url = f"https://graph.facebook.com/{api_version}/{phone_number_id}/messages"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = json.loads(resp.read().decode("utf-8") or "{}")
        msg_id = (body.get("messages") or [{}])[0].get("id")
        logger.info("WhatsApp confirmation sent to %s for order #%s (id=%s)", to, order_id, msg_id)
        return True
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        logger.error("WhatsApp send failed (HTTP %s): %s", exc.code, detail)
    except Exception as exc:  # network ya kuch aur
        logger.error("WhatsApp send failed: %s", exc)
>>>>>>> 6d183189199c5f407ddf60c59a232f870570358e
    return False