// All text from the server goes in through textContent, so a document can never add HTML.
const $ = (id) => document.getElementById(id);
const CODE_KEY = "manba-access-code";
const STATUS = {
  answered: "Javob topildi",
  conflict: "Hujjatlar bir-biriga zid",
  not_found: "Hujjatlarda javob yo'q",
  failed: "Javob olinmadi",
};

let accessCode = sessionStorage.getItem(CODE_KEY) ?? "";

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// Keeps "10 000 000" on one line.
const keepSums = (text) => text.replace(/(\d) (?=\d{3}(?!\d))/g, "$1\u00a0");

function button(text, onClick, className) {
  const node = element("button", className, text);
  node.type = "button";
  node.addEventListener("click", onClick);
  return node;
}

function listItem(child) {
  const item = document.createElement("li");
  item.append(child);
  return item;
}

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(path, options);
  } catch {
    throw new Error("Serverga ulanib bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.");
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = typeof body.detail === "string" ? body.detail : "Savol 3 tadan 500 tagacha belgidan iborat bo'lsin.";
    throw Object.assign(new Error(message), { status: response.status });
  }
  return body;
}

function post(path, body = {}) {
  return request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Access-Code": accessCode },
    body: JSON.stringify(body),
  });
}

function askForCode(message = "") {
  sessionStorage.removeItem(CODE_KEY);
  accessCode = "";
  $("ask-form").hidden = true;
  $("access-form").hidden = false;
  $("access-error").textContent = message;
  $("access-code").focus();
}

function clause({ clause: number, text }, tag = "div") {
  const row = element(tag, "clause");
  const content = element("div");
  content.append(element("p", "text", keepSums(text)));
  row.append(element("span", "number", number), content);
  return { row, content };
}

function showResult(question, status, answer, sources = []) {
  $("asked").textContent = question;
  $("status").textContent = STATUS[status];
  $("status").className = `status ${status}`;
  $("answer").textContent = keepSums(answer);
  $("sources-block").hidden = sources.length === 0;
  $("sources-title").textContent = status === "conflict" ? "Zid bandlar" : "Manba";
  $("sources").replaceChildren(
    ...sources.map((source) => {
      const { row, content } = clause(source, "li");
      content.append(
        element("p", "from", `${source.document}, ${source.effective_date} dan kuchda`),
        button("Hujjatda ko'rish", () => openDocument(source.document_id, source.clause), "open"),
      );
      return row;
    }),
  );
  $("result").hidden = false;
}

async function ask(question) {
  const submit = $("ask-button");
  if (submit.disabled) return;
  submit.disabled = true;
  submit.textContent = "Qidirilmoqda…";
  try {
    const { status, answer, sources } = await post("/api/ask", { question });
    showResult(question, status, answer, sources);
  } catch (error) {
    if (error.status === 401) return askForCode(error.message);
    showResult(question, "failed", error.message);
  } finally {
    submit.disabled = false;
    submit.textContent = "Javob olish";
  }
  $("result").scrollIntoView({ block: "start" });
}

async function openDocument(id, citedClause) {
  const body = $("document-body");
  $("document-title").textContent = "Hujjat ochilmoqda…";
  $("document-date").textContent = "";
  body.replaceChildren();
  $("document").showModal();
  try {
    const { title, effective_date, clauses } = await request(`/api/documents/${encodeURIComponent(id)}`);
    $("document-title").textContent = title;
    $("document-date").textContent = `${effective_date} dan kuchda`;
    let section;
    let cited;
    for (const item of clauses) {
      if (item.section !== section) {
        section = item.section;
        body.append(element("h3", "", section));
      }
      const { row } = clause(item);
      if (item.clause === citedClause) {
        row.classList.add("cited");
        cited = row;
      }
      body.append(row);
    }
    cited?.scrollIntoView({ block: "center" });
  } catch (error) {
    $("document-title").textContent = "Hujjat ochilmadi";
    body.append(element("p", "clause", error.message));
  }
}

$("access-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  accessCode = $("access-code").value.trim();
  try {
    await post("/api/access");
    sessionStorage.setItem(CODE_KEY, accessCode);
    $("access-form").hidden = true;
    $("ask-form").hidden = false;
    $("question").focus();
  } catch (error) {
    $("access-error").textContent = error.message;
  }
});

$("ask-form").addEventListener("submit", (event) => {
  event.preventDefault();
  ask($("question").value.trim());
});

$("question").addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    $("ask-form").requestSubmit();
  }
});

$("document-close").addEventListener("click", () => $("document").close());
$("document").addEventListener("click", (event) => {
  if (event.target === $("document")) $("document").close();
});

try {
  const info = await request("/api/collection");
  $("collection-name").textContent = info.name;
  $("collection-note").textContent = info.note;
  $("examples").append(
    ...info.examples.map((question) =>
      listItem(
        button(question, () => {
          $("question").value = question;
          ask(question);
        }),
      ),
    ),
  );
  $("documents-count").textContent = info.documents.length;
  $("documents").append(
    ...info.documents.map(({ id, title }) => listItem(button(title, () => openDocument(id)))),
  );
  if (info.code_required && !accessCode) askForCode();
  else $("ask-form").hidden = false;
} catch (error) {
  showResult("", "failed", error.message);
}
