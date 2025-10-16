document.addEventListener("DOMContentLoaded", async () => {
  console.log("✅ Menu page loaded");

  const access = localStorage.getItem("access");
  const refresh = localStorage.getItem("refresh");
  const logoutBtn = document.getElementById("logoutBtn");

  if (!access) {
    alert("⚠️ Please log in first.");
    window.location.href = "login.html";
    return;
  }

  // 🧠 Decode JWT
  function parseJwt(token) {
    try {
      return JSON.parse(atob(token.split(".")[1]));
    } catch {
      return null;
    }
  }

  const payload = parseJwt(access);
  const userId = payload?.user_id || null;
  const userEmail = payload?.email || "User";
  const userDisplay = userEmail.split("@")[0];

  // 👋 Personalized welcome message
  const header = document.querySelector("h2");
  if (header) header.textContent = `Welcome, ${userDisplay}`;

  // 🧾 Fetch all profiles
  try {
    const res = await fetch("http://127.0.0.1:8000/api/profiles/", {
      headers: { Authorization: `Bearer ${access}` },
    });
    if (!res.ok) throw new Error("Failed to fetch profiles");
    const data = await res.json();

    console.log("Profiles loaded:", data);

    const container = document.getElementById("profiles");
    if (container) {
      const profiles = data.results || data;

      // 🔹 Separate own profile
      const myProfile = profiles.find((p) => p.user === userId);
      const others = profiles.filter((p) => p.user !== userId);

      let html = "";

      // --- Show own profile first ---
      if (myProfile) {
        const loc = [myProfile.city, myProfile.state].filter(Boolean).join(", ");
        const eduOcc = [myProfile.education, myProfile.occupation]
          .filter(Boolean)
          .join(" - ");
        html += `
          <div class="profile-card highlight">
            <h3>${myProfile.user_full_name || "You"} (${myProfile.age || "-"})</h3>
            ${loc ? `<p>${loc}</p>` : ""}
            ${eduOcc ? `<p>${eduOcc}</p>` : ""}
            <p class="self-note">⭐ This is your profile</p>
          </div>
        `;
      }

      // --- Then others ---
      html += others
        .map((p) => {
          const loc = [p.city, p.state].filter(Boolean).join(", ");
          const eduOcc = [p.education, p.occupation].filter(Boolean).join(" - ");
          return `
            <div class="profile-card">
              <h3>${p.user_full_name || "Unknown"} ${
            p.age ? `(${p.age})` : ""
          }</h3>
              ${loc ? `<p>${loc}</p>` : ""}
              ${eduOcc ? `<p>${eduOcc}</p>` : ""}
            </div>
          `;
        })
        .join("");

      container.innerHTML = html;
    }
  } catch (err) {
    console.error("Error fetching profiles:", err);
  }

  // 🚪 Logout
  logoutBtn?.addEventListener("click", (e) => {
    e.preventDefault();
    if (confirm("Are you sure you want to logout?")) {
      localStorage.clear();
      alert("✅ Logged out successfully.");
      window.location.href = "login.html";
    }
  });
});
