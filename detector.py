import re

# (pattern, points, reason shown to the user)
RULES = [
    (r"\b(registration|processing|security|training|application|joining)\s+(fee|fees|charges?|deposit)\b",
     50, "Asks for a fee or deposit"),
    (r"\b(pay|send|transfer|deposit)\b[^.\n]{0,40}\b(money|amount|rs\.?|pkr|easypaisa|jazzcash)(?!\w)",
     50, "Asks you to send money"),
    (r"\b(otp|atm pin|pin code of your card|bank password|cvv)\b",
     60, "Asks for secret banking details"),
    (r"\b(earn|make)\b[^.\n]{0,30}\b(daily|per day|huge|easy money)\b",
     25, "Promises quick or very high earnings"),
    (r"\b(no interview|without interview|guaranteed job|100% job)\b",
     25, "Offers a job without proper selection"),
    (r"\b(whatsapp|telegram)\b|\b(wa\.me|t\.me)/",
     15, "Moves contact to WhatsApp or Telegram"),
    (r"\b(urgent(ly)? hiring|limited seats|apply immediately|act now)\b",
     10, "Puts pressure to act fast"),
    (r"[\w.+-]+@(gmail|yahoo|hotmail|outlook)\.com",
     15, "Uses a free email address"),
]

# Phrases like "no registration fee" are not a warning sign
SAFE_PHRASES = r"\bno\s+(registration|processing|security|training|application|joining)\s+(fee|fees|charges?|deposit)\b"


def check_job(text):
    """Return a risk score (0-100), a verdict, a CSS level and the reasons."""
    cleaned = re.sub(SAFE_PHRASES, " ", text.lower())
    score = 0
    reasons = []

    for pattern, points, reason in RULES:
        if re.search(pattern, cleaned):
            score += points
            reasons.append(reason)

    score = min(score, 100)

    if score >= 50:
        verdict, level = "Suspicious", "suspicious"
    elif score >= 20:
        verdict, level = "Be careful", "careful"
    elif reasons:
        verdict, level = "Few warning signs", "careful"
    else:
        verdict, level = "No common warning signs found", "genuine"

    return {"score": score, "verdict": verdict, "level": level, "reasons": reasons}
