const form = document.querySelector("#chatForm");
const input = document.querySelector("#messageInput");
const model = document.querySelector("#modelSelect");
const messages = document.querySelector("#messages");
const welcome = document.querySelector("#welcome");
const scrollArea = document.querySelector("#scrollArea");
const send = document.querySelector("#send");
const clear = document.querySelector("#clear");
const status = document.querySelector("#status");
let history = [];
let busy = false;

function updateControls() {
  send.disabled = busy || !input.value.trim();
  clear.disabled = busy || !messages.childElementCount;
  model.disabled = busy;
}

function scrollToLatest() {
  scrollArea.scrollTop = scrollArea.scrollHeight;
}

function addTurn(role, text, modelName, duration) {
  const turn = document.createElement("article");
  turn.className = "turn " + role;
  const label = document.createElement("div");
  label.className = "turn-label";
  const avatar = document.createElement("span");
  avatar.className = "avatar";
  avatar.textContent = role === "user" ? "Y" : "☺";
  const name = document.createElement("span");
  name.textContent = role === "user" ? "You" : "AI Assistant";
  if (role === "user") label.append(name, avatar);
  else label.append(avatar, name);
  if (modelName) {
    const tag = document.createElement("span");
    tag.className = "model-tag";
    tag.textContent = modelName;
    label.append(tag);
  }
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  const time = document.createElement("span");
  time.className = "turn-time";
  time.textContent = new Date().toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"});
  if (duration !== undefined) time.textContent += " · " + duration + "s";
  turn.append(label, bubble, time);
  messages.append(turn);
  welcome.hidden = true;
  scrollToLatest();
  return turn;
}

input.addEventListener("input", updateControls);
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    if (!send.disabled) form.requestSubmit();
  }
});
clear.addEventListener("click", () => {
  if (busy) return;
  history = [];
  messages.replaceChildren();
  welcome.hidden = false;
  status.textContent = "";
  updateControls();
  input.focus();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text || busy) return;
  const selected = model.value;
  const label = model.options[model.selectedIndex].text;
  busy = true;
  input.value = "";
  status.textContent = "";
  const userTurn = addTurn("user", text);
  const pending = addTurn("assistant", "Thinking…", label);
  updateControls();
  try {
    const response = await fetch("/generate", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message: text, model: selected, history: history.slice(-12)}),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Request failed.");
    pending.remove();
    addTurn("assistant", data.response, label, data.duration);
    history.push({role: "user", content: text}, {role: "assistant", content: data.response.slice(0, 4000)});
    history = history.slice(-12);
  } catch (error) {
    pending.remove();
    userTurn.remove();
    input.value = text;
    if (!messages.childElementCount) welcome.hidden = false;
    status.textContent = error.message || "Could not reach the server.";
  } finally {
    busy = false;
    updateControls();
    input.focus();
  }
});
updateControls();
