document.addEventListener("DOMContentLoaded", () => {
  const logoContainer = document.querySelector(".header-left");

  fetch("./logo/logo.html")
    .then(res => res.text())
    .then(html => {
      logoContainer.innerHTML = html;
    })
    .catch(err => console.error("❌ Failed to load logo:", err));
});
