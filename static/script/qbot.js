(() => {
  const form = document.getElementById("ask-form");
  const input = document.getElementById("question");
  const sendBtn = document.getElementById("send");
  const chat = document.getElementById("chat");
  const empty = document.getElementById("empty");
  const csrf = document.querySelector('meta[name="csrf-token"]').content;
  let busy = false;

  function scrollDown() {
    chat.scrollTo({ top: chat.scrollHeight, behavior: "smooth" });
  }

  function addMessage(className, text) {
    const el = document.createElement("div");
    el.className = "msg " + className;
    if (text) el.textContent = text;
    chat.appendChild(el);
    return el;
  }

  function resizeInput() {
    input.style.height = "auto";
    input.style.height = input.scrollHeight + "px";
  }

  async function ask(question) {
    if (busy || !question) return;
    busy = true;
    sendBtn.disabled = true;
    if (empty) empty.remove();

    addMessage("msg-user", question);
    const reply = addMessage("msg-ai");
    reply.innerHTML =
      '<span class="dots" role="status" aria-label="Searching the Quran"><span></span><span></span><span></span></span>';
    scrollDown();

    try {
      const res = await fetch(form.dataset.url, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify({ question }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || "Something went wrong. Please try again.");
      reply.innerHTML = data.answer; // sanitized on the server
    } catch (err) {
      reply.classList.add("error");
      reply.textContent = err.message || "Could not reach the server. Check your connection and try again.";
    } finally {
      busy = false;
      sendBtn.disabled = false;
      scrollDown();
      input.focus();
    }
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const question = input.value.trim();
    if (!question) return;
    input.value = "";
    resizeInput();
    ask(question);
  });

  // Enter sends, Shift+Enter adds a new line
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
      e.preventDefault();
      form.requestSubmit();
    }
  });
  input.addEventListener("input", resizeInput);

  document.querySelectorAll(".chip").forEach((chip) =>
    chip.addEventListener("click", () => ask(chip.textContent.trim()))
  );
})();
