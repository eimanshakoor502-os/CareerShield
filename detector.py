import re

# (pattern, points, reason shown to the user)
RULES = [
    # Money
    (r"\b(registration|processing|security|training|application|joining|verification|admission|"
     r"interview|document|uniform|kit|id card)\s+(fee|fees|charges?|deposit|payment)\b",
     50, "Asks for a fee or deposit"),
    (r"\b(advance|upfront)\s+(payment|fee|amount|money)\b|"
     r"\bpay\b[^.\n]{0,25}\b(first|in advance|upfront|before (joining|starting|you start))\b",
     50, "Asks for payment before the job starts"),
    (r"\b(send|transfer|deposit)\b[^.\n]{0,30}\b(money|amount|rs\.?|pkr|rupees)(?!\w)|"
     r"\b(easypaisa|jazzcash|sadapay|nayapay)\b[^.\n]{0,40}\b(send|pay|transfer|deposit)\b|"
     r"\b(send|pay|transfer|deposit)\b[^.\n]{0,40}\b(easypaisa|jazzcash|sadapay|nayapay|account number)\b",
     50, "Asks you to send money"),
    (r"\b(buy|purchase|pay for)\b[^.\n]{0,30}\b(uniform|id card|kit|laptop|software|course|training)\b",
     40, "Asks you to buy something to get the job"),
    # Secret and personal details
    (r"\b(otp|atm pin|card pin|pin code|bank password|cvv|card number|account password)\b",
     60, "Asks for secret banking details"),
    (r"\b(cnic|passport|bank account|account number|iban|atm card)\b[^.\n]{0,40}"
     r"\b(send|share|upload|required|provide|attach)\b|"
     r"\b(send|share|upload|provide|attach)\b[^.\n]{0,40}"
     r"\b(cnic|passport|bank account|account number|iban|atm card)\b",
     30, "Asks for ID or bank details before hiring"),
    # Too good to be true
    (r"\b(earn|make)\b[^.\n]{0,30}\b(daily|per day|huge|easy money|lakhs?|thousands?)\b|"
     r"\bguaranteed\s+(income|earning|earnings|salary|profit)\b",
     25, "Promises quick or very high earnings"),
    (r"\b(no interview|without interview|guaranteed job|100% job|instant (job|hiring|offer)|"
     r"selected without)\b",
     25, "Offers a job without proper selection"),
    (r"\b(investment|forex|crypto|bitcoin|network marketing|mlm|refer (your )?friends)\b",
     30, "Mentions investment, crypto or network marketing"),
    (r"\b(lottery|prize|winner|you have been selected)\b",
     30, "Uses lottery or prize style wording"),
    (r"\b(work from home|home based|online work|part time)\b[^.\n]{0,60}"
     r"\b(typing|ad posting|ads posting|like and share|copy paste|captcha|youtube likes|app reviews)\b|"
     r"\b(typing|copy paste|captcha|ad posting|ads posting|like and share)\b[^.\n]{0,60}"
     r"\b(work from home|home based|online|part time)\b",
     20, "Looks like a common fake online-task job"),
    # Contact and links
    (r"\b(whatsapp|telegram)\b|\b(wa\.me|t\.me)/",
     15, "Moves contact to WhatsApp or Telegram"),
    (r"[\w.+-]+@(gmail|yahoo|hotmail|outlook)\.com",
     15, "Uses a free email address"),
    (r"\b(bit\.ly|tinyurl\.com|cutt\.ly|rb\.gy|shorturl\.at|is\.gd)/",
     15, "Uses a shortened link that hides the real website"),
    (r"https?://\d{1,3}(\.\d{1,3}){3}",
     25, "Uses a number address instead of a website name"),
    (r"\b(urgent(ly)? hiring|limited seats|apply immediately|act now|last chance|hurry)\b",
     10, "Puts pressure to act fast"),
]

# Phrases like "no registration fee" are not a warning sign
SAFE_PHRASES = [
    r"\bno\s+(registration|processing|security|training|application|joining|verification|"
    r"admission|interview|document)?\s*(fee|fees|charges?|deposit|payment)\b",
    r"\b(free of cost|free of charge)\b",
    r"\b(never|do not|don't|will not|won't)\s+(ask|charge|take|request)\b[^.\n]{0,40}\b(fee|fees|money|payment|otp|pin)\b",
]


def check_job(text):
    """Return a risk score (0-100), a verdict, a CSS level and the reasons."""
    cleaned = text.lower()
    for phrase in SAFE_PHRASES:
        cleaned = re.sub(phrase, " ", cleaned)

    score = 0
    reasons = []
    for pattern, points, reason in RULES:
        if re.search(pattern, cleaned):
            score += points
            reasons.append(reason)

    letters = [c for c in text if c.isalpha()]
    if len(letters) > 80 and sum(c.isupper() for c in letters) / len(letters) > 0.4:
        score += 10
        reasons.append("Written mostly in capital letters")
    if text.count("!") >= 3:
        score += 10
        reasons.append("Uses many exclamation marks")
    if len(reasons) >= 3:
        score += 10
        reasons.append("Several warning signs appear together")

    score = min(score, 100)

    if score >= 50:
        verdict, level = "Suspicious", "suspicious"
    elif score >= 20:
        verdict, level = "Be careful", "careful"
    else:
        verdict, level = "No major warning signs", "genuine"

    return {"score": score, "verdict": verdict, "level": level, "reasons": reasons}