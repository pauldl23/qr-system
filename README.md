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
   - Set `PUBLIC_API_BASE` in `app.js`.
3. **Generate QR codes for pre-assigned users:**
   ```bash
   python backend/generate_qrs.py
   ```
   Saves PNGs to `backend/generated_qrs/<sanitized_full_name>_<token>.png` and populates `qr_token`, `status` (`unused`), and `qr_url` in Google Sheets.
4. **Run the validation API:**
   ```bash
   python backend/app.py
   ```

## 24/7 Cloud Deployment Guide (Render + GitHub Pages)

1. **Deploy the backend to Render:**
   - Push this repository to GitHub, then sign in to [Render](https://render.com/).
   - Choose **New > Blueprint**, connect `pauldl23/qr-system`, and deploy the detected `render.yaml`. The blueprint configures a free Python web service with `backend/` as its root directory.
2. **Add the private Google service-account credentials:**
   - In Render, open the new service and go to **Environment**.
   - Open `backend/credentials.json` on your own computer and copy its complete contents into the `GOOGLE_CREDENTIALS_JSON` environment variable. Save the changes to trigger a deploy.
   - Keep this JSON private: do not commit it, paste it into GitHub, or include it in logs. The local credentials file is gitignored; local development and `backend/generate_qrs.py` can continue using it.
3. **Set the deployed API URL in the frontend:**
   - Copy the service's public `https://<service-name>.onrender.com` URL from Render and add `/api` to the end.
   - Replace the placeholder value of `PUBLIC_API_BASE` near the top of `app.js` with that full URL, for example `https://my-voucher-api.onrender.com/api`.
   - Commit and push the change to `main`.
4. **Enable GitHub Pages:**
   - In the GitHub repository, open **Settings > Pages**, choose deployment from the `main` branch and the repository root, and save.
   - Once published, the frontend at `https://pauldl23.github.io/qr-system/` calls the Render API. Check `https://<service-name>.onrender.com/api/health` for `{"status":"ok"}`.

The backend and frontend are hosted remotely, so a local computer and SSH tunnel are not needed to serve voucher scans. Render's free web services may spin down after inactivity and take time to wake on the next request; choose an always-on paid instance if uninterrupted warm availability is required.
