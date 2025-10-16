document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("registerForm");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const full_name = form.elements["username"].value.trim(); // ✅ map correctly
    const email = form.elements["email"].value.trim();
    const password = form.elements["password"].value.trim();
    const confirmPassword = form.elements["confirmPassword"].value.trim();

    if (password !== confirmPassword) {
      alert("⚠️ Passwords do not match!");
      return;
    }

    try {
      const response = await fetch("http://127.0.0.1:8000/api/users/signup/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ full_name, email, password }) // ✅ correct field names
      });

      const data = await response.json();

      if (response.ok) {
        alert("✅ Registration successful! Please login now.");
        window.location.href = "login.html";
      } else {
        alert("❌ Registration failed: " + (data.detail || JSON.stringify(data)));
      }
    } catch (err) {
      console.error("Registration error:", err);
      alert("⚠️ Could not connect to server. Try again.");
    }
  });
});
