document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("loginForm");

  // ==========================
  // NORMAL LOGIN
  // ==========================
  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value.trim();

    if (!email || !password) {
      alert("⚠️ Please enter both email and password");
      return;
    }

    try {
      const response = await fetch("http://127.0.0.1:8000/api/users/login/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (response.ok) {
        // ✅ Store tokens
        localStorage.setItem("access", data.access);
        localStorage.setItem("refresh", data.refresh);

        alert("✅ Login successful!");
        window.location.href = "menu.html";
      } else {
        alert(data.detail || "❌ Invalid email or password");
      }
    } catch (err) {
      console.error("Login error:", err);
      alert("⚠️ Something went wrong. Please try again later.");
    }
  });

  // ==========================
  // SOCIAL / ALT LOGIN BUTTONS
  // ==========================
  const googleBtn = document.querySelector(".social-btn.google");
  const otpBtn = document.querySelector(".social-btn.otp");
  const emailBtn = document.querySelector(".social-btn.email");

  // 🟥 Continue with Google
  if (googleBtn) {
    googleBtn.addEventListener("click", () => {
      // Placeholder for Google OAuth redirect
      alert("🌐 Redirecting to Google Login...");
      window.location.href = "http://127.0.0.1:8000/api/auth/social/login/google/";
    });
  }

  // 🟨 Continue with Mobile OTP
  if (otpBtn) {
    otpBtn.addEventListener("click", () => {
      alert("📱 Redirecting to Mobile OTP Login...");
      window.location.href = "otp_login.html"; // or your OTP route
    });
  }

  // 🟩 Continue with Email Login
  if (emailBtn) {
    emailBtn.addEventListener("click", () => {
      alert("✉️ Redirecting to Email-based Login...");
      window.location.href = "email_login.html"; // or any email flow page
    });
  }
});
