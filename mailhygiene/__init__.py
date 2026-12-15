from .processor import (
    ValidationResult,
    clean_csv_file,
    validate_batch,
    validate_single_email,
)

__version__ = "0.1.0"
__all__ = [
    "ValidationResult",
    "validate_single_email",
    "validate_batch",
    "clean_csv_file",
]
