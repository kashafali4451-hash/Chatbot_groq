const messagesBox = document.getElementById("messages");
const input = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const resetBtn = document.getElementById("reset-btn");

// Poori conversation browser mein rakhi jati hai aur har request ke sath bheji jati hai
let history = [];

function addMessage(text, cls) {
  const div = document.createElement("div");
  div.className = "msg " + cls;
  div.textContent = text;
  messagesBox.appendChild(div);
  messagesBox.scrollTop = messagesBox.scrollHeight;
  return div;
}

async function sendMessage() {
  const text = input.value.trim();
  if (!text) return;

  addMessage(text, "user");
  history.push({ role: "user", content: text });
  input.value = "";
  sendBtn.disabled = true;
  const typing = addMessage("Typing...", "bot");

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: history }),
    });
    const data = await res.json();
    typing.remove();
    if (data.error) {
      history.pop();
      addMessage(data.error, "bot error");
    } else {
      history.push({ role: "assistant", content: data.response });
      addMessage(data.response, "bot");
    }
  } catch (err) {
    typing.remove();
    history.pop();
    addMessage("Server se connect nahi ho saka.", "bot error");
  }
  sendBtn.disabled = false;
  input.focus();
}

sendBtn.addEventListener("click", sendMessage);
input.addEventListener("keydown", (e) => { if (e.key === "Enter") sendMessage(); });

resetBtn.addEventListener("click", () => {
  history = [];
  messagesBox.innerHTML = "";
  addMessage("Nayi chat shuru ho gayi. Poochiye kya poochna hai!", "bot");
});
