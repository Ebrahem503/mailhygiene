from functools import lru_cache
import dns.exception
import dns.resolver


@lru_cache(maxsize=10000)
def has_valid_mx(domain: str, timeout: float = 3.0) -> bool:
    """
    Vérifie si un domaine possède un serveur mail valide via DNS.
    Gère le Null MX (RFC 7505) et le repli sur l'enregistrement A.
    """
    domain = domain.strip().lower()
    resolver = dns.resolver.Resolver()
    resolver.lifetime = timeout

    try:
        mx_records = resolver.resolve(domain, "MX")
        for rdata in mx_records:
            exchange = str(rdata.exchange).strip()
            # RFC 7505 : "." indique explicitement que le domaine n'accepte pas d'emails
            if exchange == "." or exchange == "":
                return False
        return len(mx_records) > 0
    except dns.resolver.NoAnswer:
        # Certains petits domaines reçoivent des mails via leur enregistrement A
        try:
            a_records = resolver.resolve(domain, "A")
            return len(a_records) > 0
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.exception.Timeout):
            return False
    except (dns.resolver.NXDOMAIN, dns.exception.Timeout, dns.resolver.NoNameservers):
        return False
