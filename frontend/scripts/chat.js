// ===============================
//  Authenticated Fetch Helper
// ===============================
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
      ...(options.headers || {}),
    },
  });

  // 🔄 Refresh token if expired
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
      response = await fetch(url, {
        ...options,
        headers: {
          "Authorization": `Bearer ${data.access}`,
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

// ===============================
//  Chat Page Logic
// ===============================
document.addEventListener("DOMContentLoaded", async () => {
  const chatMessages = document.getElementById("chatMessages");
  const chatForm = document.getElementById("chatForm");
  const chatInput = document.getElementById("chatInput");
  const nameHeader = document.getElementById("chatWithName");

  // 🧩 Load chat partner details from localStorage
  const otherUserId = localStorage.getItem("chat_receiver_id");
  const receiverName = localStorage.getItem("chat_receiver_name");

  console.log("🎯 Loaded chat target:", otherUserId, receiverName);

  // ✅ Validate user ID before continuing
  if (!otherUserId || otherUserId === "undefined" || isNaN(parseInt(otherUserId))) {
    alert("Invalid user selected for chat.");
    console.error("❌ Invalid chat_receiver_id:", otherUserId);
    localStorage.removeItem("chat_receiver_id");
    localStorage.removeItem("chat_receiver_name");
    window.location.href = "menu.html";
    return;
  }

  if (receiverName && nameHeader) {
    nameHeader.textContent = `Chat with ${receiverName}`;
  }

  // 🧠 Decode token to get logged-in user ID
  function parseJwt(token) {
    try {
      return JSON.parse(atob(token.split(".")[1]));
    } catch {
      return null;
    }
  }
  const payload = parseJwt(localStorage.getItem("access"));
  const myUserId = payload ? payload.user_id : null;

  console.log("👤 Logged-in user:", myUserId);

  // ✅ Use receiver ID as thread identifier
  const threadId = otherUserId;

  // ===============================
  //  STEP 1: Initialize Thread
  // ===============================
  async function getOrCreateThread() {
    try {
      const res = await fetchWithAuth(
        `http://127.0.0.1:8000/api/chat/threads/${threadId}/`,
        { method: "POST" }
      );

      let data = null;
      try {
        data = await res.json();
      } catch {
        console.error("⚠️ Response not JSON:", await res.text());
      }

      if (!res.ok) throw new Error(data?.detail || "Failed to start chat");

      console.log("💬 Thread ready (User ID):", threadId);
      return true;
    } catch (err) {
      console.error("❌ Error creating thread:", err);
      alert("Could not start chat. Please re-open from connections page.");
    }
  }

  // ===============================
  //  STEP 2: Load Messages
  // ===============================
  async function loadMessages() {
    try {
      const response = await fetchWithAuth(
        `http://127.0.0.1:8000/api/chat/threads/${threadId}/`
      );

      if (!response.ok) throw new Error("Failed to load messages");

      const data = await response.json();
      chatMessages.innerHTML = "";

      data.forEach((msg) => {
        const div = document.createElement("div");
        div.classList.add("message");
        div.classList.add(msg.sender === myUserId ? "sent" : "received");
        div.innerHTML = `
          <span>${msg.text}</span>
          <br>
          <small>${new Date(msg.created_at).toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          })}</small>
        `;
        chatMessages.appendChild(div);
        // ✨ Add animation
        setTimeout(() => div.classList.add("show"), 50);
      });

      chatMessages.scrollTo({
        top: chatMessages.scrollHeight,
        behavior: "smooth",
      });
    } catch (err) {
      console.error("⚠️ Error loading messages:", err);
      chatMessages.innerHTML = "<p>Error loading messages.</p>";
    }
  }

  // ===============================
  //  STEP 3: Send New Message + Typing Indicator + ✔️ Sent Tick
  // ===============================
  let typingTimeout;
  const typingIndicator = document.createElement("p");
  typingIndicator.classList.add("typing-indicator");
  typingIndicator.style.textAlign = "center";
  typingIndicator.style.fontStyle = "italic";
  typingIndicator.style.opacity = "0.7";
  typingIndicator.textContent = `${receiverName} is typing...`;

  // show "typing..." when user types
  chatInput.addEventListener("input", () => {
    if (!chatMessages.contains(typingIndicator)) {
      chatMessages.appendChild(typingIndicator);
      chatMessages.scrollTo({ top: chatMessages.scrollHeight, behavior: "smooth" });
    }
    clearTimeout(typingTimeout);
    typingTimeout = setTimeout(() => {
      if (chatMessages.contains(typingIndicator)) {
        chatMessages.removeChild(typingIndicator);
      }
    }, 1500);
  });

  chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = chatInput.value.trim();
    if (!text) return;

    try {
      const res = await fetchWithAuth(
        `http://127.0.0.1:8000/api/chat/threads/${threadId}/`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text }),
        }
      );

      const data = await res.json();
      if (res.ok) {
        chatInput.value = "";
        if (chatMessages.contains(typingIndicator)) chatMessages.removeChild(typingIndicator);

        const div = document.createElement("div");
        div.classList.add("message", "sent");
        div.innerHTML = `
          <span>${data.text}</span>
          <br>
          <small>
            ${new Date(data.created_at).toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            })} ✔️
          </small>
        `;
        chatMessages.appendChild(div);

        // ✨ Add fade-in + slide-up animation
        setTimeout(() => div.classList.add("show"), 50);

        // smooth scroll to bottom
        chatMessages.scrollTo({
          top: chatMessages.scrollHeight,
          behavior: "smooth",
        });
      } else {
        console.error("Send error:", data);
        alert(data.detail || "Message failed to send.");
      }
    } catch (err) {
      console.error("Error sending message:", err);
      alert("Could not send message. Please try again.");
    }
  });

  // 🟢 Initialize and Start Polling
  await getOrCreateThread();
  await loadMessages();
  setInterval(loadMessages, 5000);
});
