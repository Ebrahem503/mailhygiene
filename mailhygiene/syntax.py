import re

COMMON_TYPOS: dict[str, str] = {
    "gmial.com": "gmail.com",
    "gamil.com": "gmail.com",
    "gnail.com": "gmail.com",
    "gmal.com": "gmail.com",
    "gmail.con": "gmail.com",
    "gmail.co": "gmail.com",
    "hotmal.com": "hotmail.com",
    "hotmal.fr": "hotmail.fr",
    "hotmial.com": "hotmail.com",
    "outlok.com": "outlook.com",
    "outllok.com": "outlook.com",
    "outlook.con": "outlook.com",
    "yaho.com": "yahoo.com",
    "yahooo.com": "yahoo.com",
    "yahoo.con": "yahoo.com",
    "wanado.fr": "wanadoo.fr",
    "ornage.fr": "orange.fr",
}

EMAIL_REGEX = re.compile(
    r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
)


def clean_and_check_syntax(
    raw_email: str, auto_fix_typos: bool = True
) -> tuple[bool, str, bool]:
    """
    Nettoie une adresse email et vérifie sa syntaxe.

    Retourne : (is_valid, cleaned_email, typo_was_fixed)
    """
    if not raw_email or not isinstance(raw_email, str):
        return False, "", False

    email = raw_email.strip().lower()

    if not EMAIL_REGEX.match(email):
        return False, email, False

    local, domain = email.split("@", 1)
    typo_fixed = False

    if auto_fix_typos and domain in COMMON_TYPOS:
        domain = COMMON_TYPOS[domain]
        email = f"{local}@{domain}"
        typo_fixed = True

    return True, email, typo_fixed
