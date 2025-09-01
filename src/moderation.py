from typing import Optional

BANNED = {"prost", "idiot", "injuratura", "urât", "ură"}

def check_message(text: str) -> Optional[str]:
    lowered = text.lower()
    if any(word in lowered for word in BANNED):
        return ("Te rog foloseste un limbaj politicos. Mesajul tau contine termeni nepotriviti, "
                "asa ca nu il voi trimite mai departe catre modelul AI.")
    return None
