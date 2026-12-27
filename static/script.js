const form = document.querySelector("#requestForm");
const message = document.querySelector("#message");
const model = document.querySelector("#model");
const results = document.querySelector("#results");
const status = document.querySelector("#status");
const submit = document.querySelector("#submit");
const empty = document.querySelector("#empty");

document.querySelector("#example").addEventListener("click", () => {
  message.value = "My order was supposed to arrive yesterday. Can you help me track it?";
  message.focus();
});

document.querySelector("#clear").addEventListener("click", () => {
  results.replaceChildren(empty);
  status.textContent = "";
});

function addField(parent, label, value) {
  const field = document.createElement("div");
  field.className = "field";
  const title = document.createElement("strong");
  title.textContent = label;
  const content = document.createElement("span");
  content.textContent = String(value);
  field.append(title, content);
  parent.append(field);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const text = message.value.trim();
  if (!text || submit.disabled) return;
  const selected = model.value;
  submit.disabled = true;
  status.textContent = "Generating response…";
  try {
    const response = await fetch("/generate", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message: text, model: selected}),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Request failed.");
    empty.remove();
    const card = document.createElement("article");
    card.className = "result";
    const question = document.createElement("div");
    question.className = "request-text";
    question.textContent = text;
    const body = document.createElement("div");
    body.className = "result-body";
    const meta = document.createElement("div");
    meta.className = "result-meta";
    meta.textContent = data.model.toUpperCase() + " · " + data.duration + "s";
    body.append(meta);
    addField(body, "Summary", data.summary);
    addField(body, "Sentiment", data.sentiment + " / 100");
    addField(body, "Suggested reply", data.response);
    addField(body, "Next step", data.next_step);
    card.append(question, body);
    results.append(card);
    message.value = "";
    status.textContent = "";
  } catch (error) {
    status.textContent = error.message || "Could not reach the server.";
  } finally {
    submit.disabled = false;
  }
});
