// ✅ Helper to always use latest access token
async function fetchWithAuth(url, options = {}) {
  let access = localStorage.getItem("access");
  const refresh = localStorage.getItem("refresh");

  if (!access || !refresh) {
    alert("Please log in first.");
    window.location.href = "login.html";
    return;
  }

  let response = await fetch(url, {
    ...options,
    headers: {
      "Authorization": `Bearer ${access}`,
      ...(options.headers || {}), // don't overwrite Content-Type when using FormData
    },
  });

  if (response.status === 401 && refresh) {
    console.warn("⚠️ Access expired, refreshing...");

    const refreshRes = await fetch("http://127.0.0.1:8000/api/accounts/token/refresh/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    });

    if (refreshRes.ok) {
      const data = await refreshRes.json();
      localStorage.setItem("access", data.access);
      access = data.access;

      response = await fetch(url, {
        ...options,
        headers: {
          "Authorization": `Bearer ${access}`,
          ...(options.headers || {}),
        },
      });
    } else {
      alert("Session expired. Please log in again.");
      localStorage.clear();
      window.location.href = "login.html";
    }
  }
  return response;
}

// ✅ Profile setup logic
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("profileForm");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const formData = new FormData(form); // automatically picks up all inputs with name="..."

    try {
      const response = await fetchWithAuth("http://127.0.0.1:8000/api/profiles/", {
        method: "POST",
        body: formData, // sending text + file upload
      });

      const data = await response.json();

      if (!response.ok) {
        alert("Profile setup failed: " + JSON.stringify(data));
        return;
      }

      alert("✅ Profile saved successfully!");
      window.location.href = "matches.html";
    } catch (err) {
      alert("❌ Could not connect to server. Try again.");
    }
  });
});
