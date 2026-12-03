"""Flask Validation & Redemption API for the Identity-Bound Viva x Robust promo."""

import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

import gspread
from flask import Flask, jsonify, request
from flask_cors import CORS

SPREADSHEET_NAME = "Viva_Robust_Promo"
WORKSHEET_NAME = "Users"
CREDENTIALS_PATH = Path(__file__).resolve().parent / "credentials.json"

app = Flask(__name__)
CORS(app)

redeem_lock = threading.Lock()


def get_worksheet():
    """Authenticate with Google Sheets and return the Users worksheet."""
    credentials_json = os.environ.get("GOOGLE_CREDENTIALS_JSON", "").strip()
    if credentials_json:
        creds_dict = json.loads(credentials_json)
        client = gspread.service_account_from_dict(creds_dict)
    else:
        if not CREDENTIALS_PATH.exists():
            raise FileNotFoundError(
                f"Service account credentials not found at {CREDENTIALS_PATH}."
            )
        client = gspread.service_account(filename=str(CREDENTIALS_PATH))
    spreadsheet = client.open(SPREADSHEET_NAME)
    return spreadsheet.worksheet(WORKSHEET_NAME)


@app.get("/api/health")
def health_check():
    """Report that the API process is responsive."""
    return jsonify({"status": "ok"}), 200


@app.get("/api/check")
def check_token():
    """Verify whether a QR token exists and is unused."""
    token = (request.args.get("token") or "").strip()
    if not token:
        return jsonify({"valid": False, "message": "Missing QR code token."}), 400

    try:
        sheet = get_worksheet()
        cell = sheet.find(token, in_column=1)
    except Exception as exc:
        return jsonify({"valid": False, "message": f"Backend error: {exc}"}), 500

    if cell is None:
        return jsonify({"valid": False, "message": "Invalid QR code."}), 404

    row_values = sheet.row_values(cell.row)
    full_name = row_values[1].strip() if len(row_values) > 1 else ""
    status = row_values[4].strip().lower() if len(row_values) > 4 else ""

    if status != "unused":
        return (
            jsonify(
                {
                    "valid": False,
                    "message": "This QR code has already been redeemed.",
                }
            ),
            409,
        )

    return jsonify({"valid": True, "full_name": full_name}), 200


@app.post("/api/redeem")
def redeem_token():
    """Redeem a valid, unused QR token after verifying identity."""
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()
    email = (data.get("email") or "").strip().lower()

    if not token or not email:
        return (
            jsonify(
                {
                    "success": False,
                    "message": "Token and email are both required.",
                }
            ),
            400,
        )

    with redeem_lock:
        try:
            sheet = get_worksheet()
            rows = sheet.get_all_values()
        except Exception as exc:
            return (
                jsonify({"success": False, "message": f"Backend error: {exc}"}),
                500,
            )

        token_row_idx = None
        token_row = None

        for idx, row in enumerate(rows[1:], start=2):
            row_token = row[0].strip() if len(row) > 0 else ""
            row_email = row[2].strip().lower() if len(row) > 2 else ""
            row_status = row[4].strip().lower() if len(row) > 4 else ""

            if row_email == email and row_status == "used":
                return (
                    jsonify(
                        {
                            "success": False,
                            "message": "This email has already claimed its single voucher.",
                        }
                    ),
                    409,
                )

            if row_token == token:
                token_row_idx = idx
                token_row = row

        if token_row is None:
            return jsonify({"success": False, "message": "Invalid QR code."}), 404

        assigned_email = token_row[2].strip().lower() if len(token_row) > 2 else ""
        voucher_code = token_row[3].strip() if len(token_row) > 3 else ""
        status = token_row[4].strip().lower() if len(token_row) > 4 else ""

        if status != "unused":
            return (
                jsonify(
                    {
                        "success": False,
                        "message": "This QR code has already been used.",
                    }
                ),
                409,
            )

        if email != assigned_email:
            return (
                jsonify(
                    {
                        "success": False,
                        "message": "Email does not match the assigned owner of this QR code.",
                    }
                ),
                403,
            )

        timestamp = datetime.now(timezone.utc).isoformat()
        sheet.update(
            [["used", timestamp]],
            f"E{token_row_idx}:F{token_row_idx}",
            value_input_option="USER_ENTERED",
        )

    return jsonify({"success": True, "voucher_code": voucher_code}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
