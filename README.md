# Viva × Robust — Identity-Bound Single-Use QR Voucher System

An identity-bound, single-use QR voucher redemption system structured for **GitHub Pages** frontend hosting, a **Flask** validation API, and **Google Sheets** (`Viva_Robust_Promo` → `Users`) as the data store.

## Project Structure

```text
.
├── index.html
├── style.css
├── app.js
├── .gitignore
├── README.md
└── backend/
    ├── generate_qrs.py
    ├── app.py
    └── requirements.txt
```

## Google Sheets Setup

1. Create a Google Sheet named **`Viva_Robust_Promo`** with a worksheet tab named **`Users`**.
2. Set header row `A1:G1` to:
   `qr_token` | `full_name` | `email` | `voucher_code` | `status` | `redeemed_at` | `qr_url`
3. Pre-fill `full_name` (Col B), `email` (Col C), and `voucher_code` (Col D) for each recipient.
4. Share the spreadsheet as **Editor** with your Google Service Account email (`client_email` in `backend/credentials.json`).

## Usage

1. **Install backend dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```
2. **Configure URLs:**
   - Set `GITHUB_PAGES_URL` in `backend/generate_qrs.py`.
   - Set `API_BASE` in `app.js`.
3. **Generate QR codes for pre-assigned users:**
   ```bash
   python backend/generate_qrs.py
   ```
   Saves PNGs to `backend/generated_qrs/<sanitized_full_name>_<token>.png` and populates `qr_token`, `status` (`unused`), and `qr_url` in Google Sheets.
4. **Run the validation API:**
   ```bash
   python backend/app.py
   ```

## Mobile Phone QR Testing (VS Code Port Forwarding + GitHub Pages)

1. **Start the local backend and frontend servers:**
   ```bash
   python run.py
   ```
   This starts the Flask API on port `5000` and a local static server on port `5500` (`http://127.0.0.1:5500/index.html?token=RBST-XXXXXXXX`).
2. **Forward port `5000` over HTTPS:**
   - In VS Code, open the **Ports** tab (`Ctrl + ~` → **Ports** → **Forward a Port** → `5000`), then right-click the forwarded port and set **Port Visibility > Public**.
   - As a terminal fallback, run:
     ```bash
     ssh -p 443 -R0:127.0.0.1:5000 a.pinggy.io
     ```
3. **Update `PUBLIC_API_BASE` in `app.js` and push to `main`:**
   Paste the resulting `https://.../api` URL into `PUBLIC_API_BASE` in `app.js` and push to `main` so GitHub Pages (`https://pauldl23.github.io/qr-system/`) updates before scanning any PNG in `backend/generated_qrs/`.
