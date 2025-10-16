// ✅ Auth fetch helper
async function fetchWithAuth(url, options = {}) {
  let access = localStorage.getItem("access");
  const refresh = localStorage.getItem("refresh");

  if (!access || !refresh) {
    alert("Please log in first.");
    window.location.href = "login.html";
    return;
  }

  const headers = {
    "Authorization": `Bearer ${access}`,
    ...(options.headers || {}),
  };

  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    headers["Accept"] = "application/json";
  }

  let response = await fetch(url, { ...options, headers });

  // 🔄 Auto-refresh access token if expired
  if (response.status === 401 && refresh) {
    const refreshRes = await fetch("http://127.0.0.1:8000/api/accounts/token/refresh/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh }),
    });

    if (refreshRes.ok) {
      const data = await refreshRes.json();
      localStorage.setItem("access", data.access);
      headers["Authorization"] = `Bearer ${data.access}`;
      response = await fetch(url, { ...options, headers });
    } else {
      alert("Session expired. Please log in again.");
      localStorage.clear();
      window.location.href = "login.html";
    }
  }

  return response;
}

// ✅ Page logic
document.addEventListener("DOMContentLoaded", async () => {
  const matchesGrid = document.getElementById("matchesGrid");
  const currentUserEmail = localStorage.getItem("user_email"); // store this at login time

  // 🧩 Chat redirection helper
  function openChatWith(userId, userName) {
    localStorage.setItem("chat_receiver_id", userId);
    localStorage.setItem("chat_receiver_name", userName);
    window.location.href = "chat.html";
  }

  try {
    const response = await fetchWithAuth("http://127.0.0.1:8000/api/profiles/");
    const data = await response.json();

    if (!response.ok) {
      matchesGrid.innerHTML = `<p>Error loading profiles: ${JSON.stringify(data)}</p>`;
      return;
    }

    const profiles = data.results || data;
    matchesGrid.innerHTML = "";

    // ✅ Loop through profiles
    profiles.forEach(profile => {
      // ⛔ Skip showing your own profile
      if (profile.user_email === currentUserEmail) return;

      const card = document.createElement("div");
      card.classList.add("match-card");

      const photoUrl =
        profile.photos && profile.photos.length > 0
          ? profile.photos[0].image
          : "./images/profiles/default-avatar.png";

      card.innerHTML = `
        <img src="${photoUrl}" alt="${profile.gender || "Profile"}">
        <h3>${profile.user_full_name || "User"}</h3>
        <p>Age: ${profile.age || "N/A"}</p>
        <p>City: ${profile.city || "N/A"}</p>
        <div class="match-actions"></div>
      `;

      const actions = card.querySelector(".match-actions");

      // ✅ Connect button
      const connectBtn = document.createElement("button");
      connectBtn.textContent = "Connect";
      connectBtn.classList.add("btn-connect");
      connectBtn.onclick = async () => {
        // ⛔ Prevent sending request to self
        if (profile.user_email === currentUserEmail) {
          alert("⚠️ You cannot send a connection request to yourself!");
          return;
        }

        try {
          const res = await fetch("http://127.0.0.1:8000/api/interactions/connections/", {
            method: "POST",
            headers: {
              "Authorization": `Bearer ${localStorage.getItem("access")}`,
              "Content-Type": "application/json",
              "Accept": "application/json"
            },
            body: JSON.stringify({
              receiver_user_id: parseInt(profile.user), // ✅ Correct field (User ID)
              message: "Let's connect"
            })
          });

          const data = await res.json();

          if (res.ok) {
            connectBtn.disabled = true;
            connectBtn.textContent = "Requested ✅";
          } else if (data.detail === "Request already exists") {
            connectBtn.disabled = true;
            connectBtn.textContent = "Already Requested ⚠️";
          } else if (data.detail && data.detail.includes("already connected")) {
            connectBtn.disabled = true;
            connectBtn.textContent = "Already Connected 💬";
          } else {
            alert("❌ " + (data.detail || "Error sending request"));
          }
        } catch (err) {
          console.error("Error sending request:", err);
          alert("Something went wrong while sending request.");
        }
      };

      // ✅ Chat button (always available, opens chat page)
      const chatBtn = document.createElement("button");
      chatBtn.textContent = "Chat";
      chatBtn.classList.add("btn-chat");
      chatBtn.onclick = () => {
        openChatWith(profile.user, profile.user_full_name || "User");
      };

      // Append buttons
      actions.appendChild(connectBtn);
      actions.appendChild(chatBtn);

      card.appendChild(actions);
      matchesGrid.appendChild(card);
    });

  } catch (err) {
    console.error("Error:", err);
    matchesGrid.innerHTML = "<p>Error loading profiles.</p>";
  }
});
