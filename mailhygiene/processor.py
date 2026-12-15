import csv
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from .dns_checker import has_valid_mx
from .disposable import is_disposable_domain
from .syntax import clean_and_check_syntax


@dataclass
class ValidationResult:
    original: str
    cleaned: str
    valid: bool
    reason: str
    typo_fixed: bool = False


def validate_single_email(
    raw_email: str, auto_fix_typos: bool = True, check_mx: bool = True
) -> ValidationResult:
    """Valide une adresse email à travers les 4 étapes de filtrage."""
    is_valid_syntax, cleaned, typo_fixed = clean_and_check_syntax(
        raw_email, auto_fix_typos=auto_fix_typos
    )
    if not is_valid_syntax:
        return ValidationResult(
            original=raw_email,
            cleaned=cleaned,
            valid=False,
            reason="invalid_syntax",
            typo_fixed=False,
        )

    _, domain = cleaned.split("@", 1)

    if is_disposable_domain(domain):
        return ValidationResult(
            original=raw_email,
            cleaned=cleaned,
            valid=False,
            reason="disposable_domain",
            typo_fixed=typo_fixed,
        )

    if check_mx and not has_valid_mx(domain):
        return ValidationResult(
            original=raw_email,
            cleaned=cleaned,
            valid=False,
            reason="no_mx_record",
            typo_fixed=typo_fixed,
        )

    return ValidationResult(
        original=raw_email,
        cleaned=cleaned,
        valid=True,
        reason="ok",
        typo_fixed=typo_fixed,
    )


def validate_batch(
    emails: list[str],
    auto_fix_typos: bool = True,
    check_mx: bool = True,
    max_workers: int = 20,
) -> list[ValidationResult]:
    """Valide une liste d'emails en parallèle via ThreadPoolExecutor."""
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(
                validate_single_email, email, auto_fix_typos, check_mx
            )
            for email in emails
        ]
        return [f.result() for f in futures]


def _read_csv_with_fallback(path: Path) -> tuple[list[dict[str, str]], list[str], str]:
    """Lit un fichier CSV en détectant automatiquement l'encodage et le séparateur."""
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            content = path.read_text(encoding=encoding)
            sample = content[:2048]
            delimiter = ";" if sample.count(";") > sample.count(",") else ","
            lines = content.splitlines()
            reader = csv.DictReader(lines, delimiter=delimiter)
            rows = list(reader)
            fieldnames = list(reader.fieldnames or [])
            return rows, fieldnames, delimiter
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Impossible de décoder le fichier CSV : {path}")


def clean_csv_file(
    input_path: str | Path,
    clean_output_path: str | Path = "clean_emails.csv",
    rejected_output_path: str | Path = "rejected_emails.csv",
    email_column: str | None = None,
    auto_fix_typos: bool = True,
    check_mx: bool = True,
    deduplicate: bool = True,
) -> dict[str, int]:
    """
    Nettoie un fichier CSV complet et génère deux fichiers :
    - clean_output_path : lignes valides avec emails nettoyés
    - rejected_output_path : lignes rejetées avec la raison précise
    """
    in_path = Path(input_path)
    rows, fieldnames, delimiter = _read_csv_with_fallback(in_path)

    if not rows or not fieldnames:
        raise ValueError("Le fichier CSV est vide ou sans en-têtes.")

    # Détection automatique de la colonne email si non précisée
    if email_column is None:
        candidates = [c for c in fieldnames if "mail" in c.lower()]
        if not candidates:
            raise ValueError(
                f"Aucune colonne 'email' détectée parmi : {fieldnames}. Précisez email_column."
            )
        email_column = candidates[0]

    raw_emails = [row.get(email_column, "") for row in rows]
    results = validate_batch(
        raw_emails, auto_fix_typos=auto_fix_typos, check_mx=check_mx
    )

    clean_rows: list[dict[str, str]] = []
    rejected_rows: list[dict[str, str]] = []
    seen_emails: set[str] = set()
    stats = {
        "total": len(rows),
        "valid": 0,
        "rejected": 0,
        "duplicates_removed": 0,
        "typos_fixed": 0,
    }

    for row, res in zip(rows, results):
        if res.valid:
            if deduplicate and res.cleaned in seen_emails:
                stats["duplicates_removed"] += 1
                bad_row = dict(row)
                bad_row["rejection_reason"] = "duplicate_email"
                rejected_rows.append(bad_row)
                continue

            seen_emails.add(res.cleaned)
            good_row = dict(row)
            good_row[email_column] = res.cleaned
            if res.typo_fixed:
                stats["typos_fixed"] += 1
            clean_rows.append(good_row)
            stats["valid"] += 1
        else:
            bad_row = dict(row)
            bad_row["rejection_reason"] = res.reason
            rejected_rows.append(bad_row)
            stats["rejected"] += 1

    with open(clean_output_path, "w", newline="", encoding="utf-8") as f_clean:
        writer = csv.DictWriter(f_clean, fieldnames=fieldnames, delimiter=delimiter)
        writer.writeheader()
        writer.writerows(clean_rows)

    rejected_fieldnames = fieldnames + ["rejection_reason"]
    with open(rejected_output_path, "w", newline="", encoding="utf-8") as f_rej:
        writer = csv.DictWriter(
            f_rej, fieldnames=rejected_fieldnames, delimiter=delimiter
        )
        writer.writeheader()
        writer.writerows(rejected_rows)

    return stats
