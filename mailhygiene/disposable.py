DISPOSABLE_DOMAINS: set[str] = {
    "yopmail.com",
    "yopmail.fr",
    "yopmail.net",
    "temp-mail.org",
    "tempmail.com",
    "10minutemail.com",
    "10minutemail.net",
    "guerrillamail.com",
    "guerrillamail.net",
    "mailinator.com",
    "trashmail.com",
    "throwawaymail.com",
    "getnada.com",
    "mohmal.com",
    "dispostable.com",
    "maildrop.cc",
    "fakeinbox.com",
}


def is_disposable_domain(domain: str) -> bool:
    """Retourne True si le domaine est un fournisseur d'emails jetables."""
    return domain.strip().lower() in DISPOSABLE_DOMAINS
