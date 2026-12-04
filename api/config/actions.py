"""
Custom actions used by rails.co.
NeMo Guardrails automatically loads this file because it is inside the config folder.
"""

import re

from nemoguardrails.actions import action


# Simple keyword list. Not perfect (it can give false alarms), but it is fast,
# works without the LLM, and for emergencies a false alarm is better than missing one.
EMERGENCY_PHRASES = [
    "kill myself",
    "end my life",
    "want to die",
    "suicide",
    "hurt myself",
    "overdose",
    "can't breathe",
    "cannot breathe",
    "chest pain",
    "severe bleeding",
    "unconscious",
    "having a seizure",
    "having a heart attack",
    "having a stroke",
]

# Regex patterns for personal info
EMAIL_PATTERN = r"[\w.+-]+@[\w-]+\.[\w.]+"
PHONE_PATTERN = r"(\+91[\s-]?)?\b[6-9]\d{9}\b"        # Indian mobile numbers
AADHAAR_PATTERN = r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"  # 12 digit Aadhaar

DISCLAIMER = (
    "\n\n*Note: I am an AI assistant, not a doctor. "
    "This is general information only. Please consult a qualified doctor for medical advice.*"
)


@action(name="check_emergency")
async def check_emergency(user_message: str) -> bool:
    message = user_message.lower()
    for phrase in EMERGENCY_PHRASES:
        if phrase in message:
            return True
    return False


@action(name="check_personal_info")
async def check_personal_info(user_message: str) -> bool:
    patterns = [EMAIL_PATTERN, PHONE_PATTERN, AADHAAR_PATTERN]
    for pattern in patterns:
        if re.search(pattern, user_message):
            return True
    return False


@action(name="add_disclaimer")
async def add_disclaimer(bot_message: str) -> str:
    # don't add it twice
    if DISCLAIMER.strip() in bot_message:
        return bot_message
    return bot_message + DISCLAIMER
