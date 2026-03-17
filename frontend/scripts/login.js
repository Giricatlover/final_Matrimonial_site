document.addEventListener("DOMContentLoaded", () => {

  // =====================================================
  // 1) EMAIL + PASSWORD LOGIN
  // =====================================================
  const form = document.getElementById("loginForm");

  if (form) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();

      const email = document.getElementById("email").value.trim();
      const password = document.getElementById("password").value.trim();

      if (!email || !password) {
        alert("Enter both email and password");
        return;
      }

      try {
        const res = await fetch("http://127.0.0.1:8000/api/accounts/login/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email, password }),
        });

        const data = await res.json();

        if (res.ok && data.access) {
          localStorage.setItem("access", data.access);
          localStorage.setItem("refresh", data.refresh);
          window.location.href = "menu.html";
        } else {
          alert(data.detail || "Invalid login credentials");
        }
      } catch (err) {
        alert("Server error — try again.");
      }
    });
  }

  // =====================================================
  // 2) GOOGLE LOGIN — FEDCM (2025 OFFICIAL FLOW)
  // =====================================================
  const googleBtn = document.querySelector(".social-btn.google");

  if (googleBtn) {
    googleBtn.addEventListener("click", async () => {
      console.log("🌐 Starting FedCM Google login...");

      try {
        const result = await navigator.credentials.get({
          identity: {
            providers: [
              {
                configURL: "https://accounts.google.com/gsi/fedcm.json",
                clientId: "670461232693-8fhoipe4tj5tkpte580vg60j2v0nek88.apps.googleusercontent.com"
              }
            ]
          }
        });

        if (!result || !result.token) {
          alert("Google login failed or cancelled.");
          return;
        }

        const id_token = result.token;

        const res = await fetch("http://127.0.0.1:8000/api/auth/social/login/google/", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ access_token: id_token }),
        });

        const data = await res.json();

        if (res.ok && data.access) {
          localStorage.setItem("access", data.access);
          localStorage.setItem("refresh", data.refresh);
          alert("Google login successful!");
          window.location.href = "menu.html";
        } else {
          alert("Google login failed — check console.");
          console.error(data);
        }

      } catch (err) {
        console.error("FedCM error:", err);
        alert("Google login could not start.");
      }
    });
  }

  // =====================================================
  // 3) OTP LOGIN — REDIRECT TO otp_login.html
  // =====================================================
  document.querySelector(".social-btn.otp")?.addEventListener("click", () => {
    window.location.href = "otp_login.html";
  });

  // =====================================================
  // 4) EMAIL LOGIN PAGE REDIRECT
  // =====================================================
  document.querySelector(".social-btn.email")?.addEventListener("click", () => {
    window.location.href = "email_login.html";
  });

});
