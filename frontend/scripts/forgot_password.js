document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("forgotForm");

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    alert("Password reset link sent to your email (demo).");
    window.location.href = "login.html"; // Redirect back to login
  });
});
