from unittest.mock import patch
from mailhygiene.syntax import clean_and_check_syntax
from mailhygiene.disposable import is_disposable_domain
from mailhygiene.processor import validate_single_email, clean_csv_file


def test_syntax_and_typo_fixing():
    valid, cleaned, fixed = clean_and_check_syntax("  Alice@GMIAL.COM ")
    assert valid is True
    assert cleaned == "alice@gmail.com"
    assert fixed is True

    valid_bad, _, _ = clean_and_check_syntax("not-an-email")
    assert valid_bad is False


def test_disposable_detection():
    assert is_disposable_domain("yopmail.com") is True
    assert is_disposable_domain("gmail.com") is False


@patch("mailhygiene.processor.has_valid_mx")
def test_validate_single_email_mocked_dns(mock_mx):
    mock_mx.return_value = True
    res = validate_single_email("bob@entreprise.fr")
    assert res.valid is True
    assert res.reason == "ok"

    mock_mx.return_value = False
    res_no_mx = validate_single_email("bob@domaine-mort.fr")
    assert res_no_mx.valid is False
    assert res_no_mx.reason == "no_mx_record"


@patch("mailhygiene.processor.has_valid_mx", return_value=True)
def test_clean_csv_file_end_to_end(mock_mx, tmp_path):
    input_csv = tmp_path / "contacts.csv"
    clean_csv = tmp_path / "clean.csv"
    rejected_csv = tmp_path / "rejected.csv"

    input_csv.write_text(
        "name;email\n"
        "Alice;ALICE@GMIAL.COM\n"
        "Alice Dup;alice@gmail.com\n"
        "Spam;test@yopmail.com\n",
        encoding="utf-8",
    )

    stats = clean_csv_file(input_csv, clean_csv, rejected_csv)
    assert stats["total"] == 3
    assert stats["valid"] == 1
    assert stats["typos_fixed"] == 1
    assert stats["duplicates_removed"] == 1
    assert stats["rejected"] == 1
