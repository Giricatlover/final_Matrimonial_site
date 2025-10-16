// ✅ Universal Auth Fetch Helper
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

  // 🔄 Handle token expiry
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

// ✅ Chat Redirect Helper
function openChatWith(userId, userName) {
  console.log("💬 Opening chat with:", userName, "(ID:", userId, ")");
  if (!userId || userId === "undefined" || userId === null || isNaN(parseInt(userId))) {
    alert("Invalid user selected for chat.");
    console.error("❌ Invalid chat_receiver_id:", userId);
    return;
  }
  localStorage.setItem("chat_receiver_id", userId);
  localStorage.setItem("chat_receiver_name", userName);
  window.location.href = "chat.html";
}

// ✅ DOM Ready
document.addEventListener("DOMContentLoaded", async () => {
  const receivedBox = document.getElementById("receivedBox");
  const sentBox = document.getElementById("sentBox");

  try {
    // === RECEIVED REQUESTS ===
    const receivedRes = await fetchWithAuth(
      "http://127.0.0.1:8000/api/interactions/connections/list/?box=received"
    );
    const received = await receivedRes.json();

    receivedBox.innerHTML = "";
    if (!Array.isArray(received) || received.length === 0) {
      receivedBox.innerHTML = "<p>No received requests.</p>";
    } else {
      received.forEach(req => {
        const senderId = req.sender || req.sender_id || null;
        const senderName = req.sender_name || "Unknown User";

        const div = document.createElement("div");
        div.classList.add("connection-card");
        div.innerHTML = `<p><strong>${senderName}</strong> wants to connect with you.</p>`;

        // 🟡 Pending
        if (req.status === "pending") {
          const acceptBtn = document.createElement("button");
          acceptBtn.textContent = "Accept ✅";
          acceptBtn.onclick = async () => {
            const res = await fetchWithAuth(
              `http://127.0.0.1:8000/api/interactions/connections/${req.id}/`,
              {
                method: "PATCH",
                body: JSON.stringify({ status: "accepted" }),
              }
            );
            if (res.ok) {
              div.innerHTML = `<p><strong>${senderName}</strong> - Accepted ✅</p>`;
            } else {
              console.error("❌ Failed to accept:", await res.text());
              alert("Failed to accept request.");
            }
          };

          const rejectBtn = document.createElement("button");
          rejectBtn.textContent = "Reject ❌";
          rejectBtn.onclick = async () => {
            const res = await fetchWithAuth(
              `http://127.0.0.1:8000/api/interactions/connections/${req.id}/`,
              {
                method: "PATCH",
                body: JSON.stringify({ status: "declined" }),
              }
            );
            if (res.ok) {
              div.innerHTML = `<p><strong>${senderName}</strong> - Rejected ❌</p>`;
            } else {
              console.error("❌ Failed to reject:", await res.text());
              alert("Failed to reject request.");
            }
          };

          div.appendChild(acceptBtn);
          div.appendChild(rejectBtn);
        }

        // 🟢 Accepted
        else if (req.status === "accepted") {
          const chatBtn = document.createElement("button");
          chatBtn.textContent = "Chat 💬";
          chatBtn.onclick = () => openChatWith(senderId, senderName);
          div.appendChild(chatBtn);
        }

        // 🔴 Rejected / Others
        else {
          div.innerHTML += `<p>Status: ${req.status || "unknown"}</p>`;
        }

        receivedBox.appendChild(div);
      });
    }

    // === SENT REQUESTS ===
    const sentRes = await fetchWithAuth(
      "http://127.0.0.1:8000/api/interactions/connections/list/?box=sent"
    );
    const sent = await sentRes.json();

    sentBox.innerHTML = "";
    if (!Array.isArray(sent) || sent.length === 0) {
      sentBox.innerHTML = "<p>No sent requests.</p>";
    } else {
      sent.forEach(req => {
        const receiverId = req.receiver || req.receiver_id || null;
        const receiverName = req.receiver_name || "Unknown User";

        const div = document.createElement("div");
        div.classList.add("connection-card");
        div.innerHTML = `<p>You sent a request to <strong>${receiverName}</strong>.</p>`;

        // 🟡 Pending
        if (req.status === "pending") {
          div.innerHTML += "<p>Status: Pending ⏳</p>";
        }

        // 🟢 Accepted
        else if (req.status === "accepted") {
          const chatBtn = document.createElement("button");
          chatBtn.textContent = "Chat 💬";
          chatBtn.onclick = () => openChatWith(receiverId, receiverName);
          div.appendChild(chatBtn);
        }

        // 🔴 Rejected
        else if (req.status === "declined" || req.status === "rejected") {
          div.innerHTML += "<p>Status: Rejected ❌</p>";
        }

        sentBox.appendChild(div);
      });
    }
  } catch (err) {
    console.error("❌ Error loading connections:", err);
    receivedBox.innerHTML = "<p>Error loading received requests.</p>";
    sentBox.innerHTML = "<p>Error loading sent requests.</p>";
  }
});
