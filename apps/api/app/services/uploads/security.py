"""
Upload Security Verification (U08).
Rejects macro-enabled files (.xlsm), password-protected/encrypted files,
zip bombs, and enforces size limits.
"""

import io
import zipfile

MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB
MAX_UNCOMPRESSED_RATIO = 100  # Zip bomb safety ratio
FORBIDDEN_EXTENSIONS = {".xlsm", ".xltm", ".xla", ".xlam", ".exe", ".sh", ".bat", ".cmd", ".vbs"}


class SecurityError(Exception):
    def __init__(self, message: str, code: str = "SECURITY_VIOLATION"):
        super().__init__(message)
        self.message = message
        self.code = code


def verify_file_security(filename: str, content: bytes) -> None:
    """
    Validate file per U08:
    - Reject forbidden or macro extensions (.xlsm)
    - Check size limits
    - Check for encrypted / password-protected Excel/ZIP files
    - Check for zip bombs
    """
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise SecurityError(
            f"File size {len(content) / (1024 * 1024):.1f}MB exceeds limit of 50MB",
            code="FILE_TOO_LARGE",
        )

    lower_name = filename.lower()
    for ext in FORBIDDEN_EXTENSIONS:
        if lower_name.endswith(ext):
            raise SecurityError(
                f"File type '{ext}' (macro-enabled or executable) is prohibited for security reasons",
                code="MACRO_FILE_PROHIBITED",
            )

    # If it is a zip-based file (.xlsx, .zip)
    if content.startswith(b"PK\x03\x04"):
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as zf:
                # Check for password protection
                for zinfo in zf.infolist():
                    if zinfo.flag_bits & 0x1:
                        raise SecurityError(
                            "File is password-protected or encrypted; please upload an unencrypted file",
                            code="FILE_ENCRYPTED",
                        )

                # Check for zip bomb (ratio of uncompressed to compressed size)
                total_uncompressed = sum(zinfo.file_size for zinfo in zf.infolist())
                if (
                    len(content) > 0
                    and (total_uncompressed / len(content)) > MAX_UNCOMPRESSED_RATIO
                ):
                    raise SecurityError(
                        "File exceeds safe compression ratio (potential zip bomb)",
                        code="ZIP_BOMB_DETECTED",
                    )
        except zipfile.BadZipFile as e:
            raise SecurityError("Corrupted or malformed archive", code="CORRUPTED_ARCHIVE") from e
