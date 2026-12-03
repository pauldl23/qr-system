const API_BASE = "https://<YOUR-API-URL>/api";

const loadingView = document.getElementById("loading-view");
const formView = document.getElementById("form-view");
const successView = document.getElementById("success-view");
const errorView = document.getElementById("error-view");

const welcomeHeading = document.getElementById("welcome-heading");
const redeemForm = document.getElementById("redeem-form");
const emailInput = document.getElementById("email-input");
const inlineError = document.getElementById("inline-error");
const submitBtn = document.getElementById("submit-btn");

const voucherCodeEl = document.getElementById("voucher-code");
const copyBtn = document.getElementById("copy-btn");
const errorMessageEl = document.getElementById("error-message");

function showView(view) {
  [loadingView, formView, successView, errorView].forEach((el) => {
    el.classList.add("hidden");
  });
  view.classList.remove("hidden");
}

function showBlocked(message) {
  errorMessageEl.textContent = message;
  showView(errorView);
}

function showInlineError(message) {
  inlineError.textContent = message;
  inlineError.classList.remove("hidden");
}

function clearInlineError() {
  inlineError.textContent = "";
  inlineError.classList.add("hidden");
}

async function init() {
  const params = new URLSearchParams(window.location.search);
  const token = (params.get("token") || "").trim();

  if (!token) {
    showBlocked("Missing QR token. Please scan a valid Viva x Robust QR code.");
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/check?token=${encodeURIComponent(token)}`);
    const data = await res.json();

    if (!res.ok || !data.valid) {
      showBlocked(data.message || "This QR code is invalid or already redeemed.");
      return;
    }

    welcomeHeading.textContent = data.full_name
      ? `Welcome, ${data.full_name}!`
      : "Welcome!";
    showView(formView);
  } catch (err) {
    showBlocked("Unable to reach the verification server. Please try again later.");
  }

  redeemForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearInlineError();

    const email = emailInput.value.trim();
    if (!email) {
      showInlineError("Please enter your registered email address.");
      return;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = "Verifying...";

    try {
      const res = await fetch(`${API_BASE}/redeem`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, email }),
      });
      const data = await res.json();

      if (res.status === 403) {
        showInlineError(
          data.message || "Email does not match the assigned owner of this QR code."
        );
        submitBtn.disabled = false;
        submitBtn.textContent = "Unlock My Voucher";
        return;
      }

      if (!res.ok || !data.success) {
        showBlocked(data.message || "Unable to redeem this QR code.");
        return;
      }

      voucherCodeEl.textContent = data.voucher_code;
      showView(successView);
    } catch (err) {
      showInlineError("Network error. Please check your connection and try again.");
      submitBtn.disabled = false;
      submitBtn.textContent = "Unlock My Voucher";
    }
  });

  copyBtn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(voucherCodeEl.textContent);
      copyBtn.textContent = "Copied!";
      setTimeout(() => {
        copyBtn.textContent = "Copy";
      }, 2000);
    } catch {
      copyBtn.textContent = "Copy failed";
    }
  });
}

init();
