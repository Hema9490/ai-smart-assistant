const sessionId = "session-" + Math.random().toString(36).slice(2, 10);

const docForm = document.getElementById("doc-form");
const docTitle = document.getElementById("doc-title");
const docContent = document.getElementById("doc-content");
const docStatus = document.getElementById("doc-status");
const docList = document.getElementById("doc-list");

const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const chatWindow = document.getElementById("chat-window");

async function loadDocuments() {
  const res = await fetch("/api/documents");
  const docs = await res.json();
  docList.innerHTML = "";
  docs.forEach((d) => {
    const li = document.createElement("li");
    li.innerHTML = `<span>${d.title} <em>(${d.chunk_count} chunks)</em></span>`;
    const delBtn = document.createElement("button");
    delBtn.textContent = "Delete";
    delBtn.onclick = async () => {
      await fetch(`/api/documents/${d.id}`, { method: "DELETE" });
      loadDocuments();
    };
    li.appendChild(delBtn);
    docList.appendChild(li);
  });
}

docForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  docStatus.textContent = "Adding...";
  const res = await fetch("/api/documents", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: docTitle.value, content: docContent.value }),
  });
  if (res.ok) {
    docStatus.textContent = "Document added ✓";
    docTitle.value = "";
    docContent.value = "";
    loadDocuments();
  } else {
    const err = await res.json();
    docStatus.textContent = "Error: " + (err.error || "failed to add document");
  }
});

function appendMessage(role, text, meta) {
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  div.textContent = text;
  if (meta) {
    const span = document.createElement("span");
    span.className = "meta";
    span.textContent = meta;
    div.appendChild(span);
  }
  chatWindow.appendChild(div);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = chatInput.value.trim();
  if (!message) return;
  appendMessage("user", message);
  chatInput.value = "";

  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, message }),
  });
  const data = await res.json();
  if (res.ok) {
    const meta = `${data.latency_ms}ms${data.used_fallback ? " · fallback mode" : ""}`;
    appendMessage("assistant", data.answer, meta);
  } else {
    appendMessage("assistant", "Error: " + (data.error || "something went wrong"));
  }
});

loadDocuments();
