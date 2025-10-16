document.addEventListener("DOMContentLoaded", () => {
  // Protect only these pages
  
  const currentPage = window.location.pathname.split("/").pop();

  const access = localStorage.getItem("access");

  if (protectedPages.includes(currentPage) && !access) {
    alert("Please log in first.");
    window.location.href = "login.html";
  }

  // Allow menu.html to always load
  if (currentPage === "menu.html" && !access) {
    console.warn("⚠️ Menu loaded without token. Limited functionality.");
  }
});
