"""Batch QR Code Generator for the Identity-Bound Viva x Robust promo."""

import re
import secrets
from pathlib import Path

import gspread
import qrcode

SPREADSHEET_NAME = "Viva_Robust_Promo"
WORKSHEET_NAME = "Users"
GITHUB_PAGES_URL = "https://<YOUR-USERNAME>.github.io/viva-robust-qr/"

BASE_DIR = Path(__file__).resolve().parent
CREDENTIALS_PATH = BASE_DIR / "credentials.json"
OUTPUT_DIR = BASE_DIR / "generated_qrs"


def get_worksheet():
    """Authenticate with Google Sheets and return the Users worksheet."""
    if not CREDENTIALS_PATH.exists():
        raise FileNotFoundError(
            f"Service account credentials not found at {CREDENTIALS_PATH}. "
            "See README.md for setup instructions."
        )
    client = gspread.service_account(filename=str(CREDENTIALS_PATH))
    spreadsheet = client.open(SPREADSHEET_NAME)
    return spreadsheet.worksheet(WORKSHEET_NAME)


def generate_token() -> str:
    """Generate a unique RBST-<8-char-uppercase-hex> token."""
    return f"RBST-{secrets.token_hex(4).upper()}"


def sanitize_filename(name: str) -> str:
    """Sanitize a full name for safe use in a PNG filename."""
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", name.strip())
    return cleaned.strip("_") or "user"


def create_qr_image(url: str, output_path: Path) -> None:
    """Encode a scan URL into a PNG QR code image."""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output_path)


def generate_for_assigned_users() -> None:
    """Generate QR codes for pre-assigned Users rows that do not yet have a qr_token."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sheet = get_worksheet()
    rows = sheet.get_all_values()

    if len(rows) <= 1:
        print("No user rows found in the Users worksheet.")
        return

    existing_tokens = {
        row[0].strip() for row in rows[1:] if len(row) > 0 and row[0].strip()
    }
    generated_count = 0

    for row_idx, row in enumerate(rows[1:], start=2):
        qr_token = row[0].strip() if len(row) > 0 else ""
        full_name = row[1].strip() if len(row) > 1 else ""
        email = row[2].strip() if len(row) > 2 else ""
        voucher_code = row[3].strip() if len(row) > 3 else ""

        if qr_token or not (full_name and email and voucher_code):
            continue

        token = generate_token()
        while token in existing_tokens:
            token = generate_token()
        existing_tokens.add(token)

        scan_url = f"{GITHUB_PAGES_URL}?token={token}"
        safe_name = sanitize_filename(full_name)
        qr_path = OUTPUT_DIR / f"{safe_name}_{token}.png"
        create_qr_image(scan_url, qr_path)

        sheet.update([[token]], f"A{row_idx}", value_input_option="USER_ENTERED")
        sheet.update(
            [["unused", "", scan_url]],
            f"E{row_idx}:G{row_idx}",
            value_input_option="USER_ENTERED",
        )

        generated_count += 1
        print(f"Row {row_idx}: {full_name} -> {qr_path.name}")

    print(
        f"Done. Generated {generated_count} QR code(s) in {OUTPUT_DIR} "
        f"for '{SPREADSHEET_NAME}' -> '{WORKSHEET_NAME}'."
    )


if __name__ == "__main__":
    generate_for_assigned_users()
