import argparse
import time
from .processor import clean_csv_file


def main() -> None:
    parser = argparse.ArgumentParser(
        description="MailHygiene - Nettoyeur et validateur de listes d'emails CSV."
    )
    parser.add_argument("input_csv", help="Chemin vers le fichier CSV d'entrée")
    parser.add_argument(
        "-o", "--output", default="clean_emails.csv", help="Fichier CSV propre en sortie"
    )
    parser.add_argument(
        "-r",
        "--rejected",
        default="rejected_emails.csv",
        help="Fichier CSV des emails rejetés",
    )
    parser.add_argument(
        "-c", "--column", default=None, help="Nom de la colonne contenant les emails"
    )
    parser.add_argument(
        "--no-fix-typos",
        action="store_true",
        help="Désactiver la correction automatique des fautes de frappe",
    )
    parser.add_argument(
        "--no-mx",
        action="store_true",
        help="Désactiver la vérification DNS/MX",
    )

    args = parser.parse_args()
    start = time.perf_counter()

    stats = clean_csv_file(
        input_path=args.input_csv,
        clean_output_path=args.output,
        rejected_output_path=args.rejected,
        email_column=args.column,
        auto_fix_typos=not args.no_fix_typos,
        check_mx=not args.no_mx,
    )

    elapsed = time.perf_counter() - start
    print(f"\n--- Rapport MailHygiene ({elapsed:.2f}s) ---")
    print(f"Total traité        : {stats['total']}")
    print(f"Emails valides      : {stats['valid']} (dont {stats['typos_fixed']} fautes corrigées)")
    print(f"Emails rejetés      : {stats['rejected']}")
    print(f"Doublons supprimés  : {stats['duplicates_removed']}")
    print(f"Fichiers générés    : {args.output} et {args.rejected}\n")


if __name__ == "__main__":
    main()
