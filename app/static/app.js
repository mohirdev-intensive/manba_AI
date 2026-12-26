import { language, place, setLanguage, t } from "./language.js";

// All text from the server goes in through textContent, so a document can never add HTML.
const $ = (id) => document.getElementById(id);
const CODE_KEY = "manba-access-code";
const HISTORY_KEY = "manba-history";
const HISTORY_LIMIT = 100;
const OWN_LIFETIME = 24 * 60 * 60 * 1000; // the server keeps uploaded documents this long
const STATUS = {
  answered: "Javob topildi",
  conflict: "Hujjatlar bir-biriga zid",
  not_found: "Hujjatlarda javob yo'q",
  failed: "Javob olinmadi",
  waiting: "Qidirilmoqda…",
};

const sheet = $("sheet");
let info; // the sample collection, from the server
let chosen = "sample"; // which documents answer: "sample" or "mine"
let mine = []; // { id, title, size } or, while a file is read or refused, { title, state, bad }
// Messages stay in Uzbek in these objects and are translated when they are drawn.
let cited = [];
let accessCode = sessionStorage.getItem(CODE_KEY) ?? "";

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// Keeps "10 000 000" on one line.
const keepSums = (text) => text.replace(/(\d) (?=\d{3}(?!\d))/g, "$1\u00a0");

// Titles come in capitals, which are hard to read in a list.
const readable = (title) =>
  title === title.toUpperCase() ? title[0] + title.slice(1).toLowerCase() : title;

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
    const message = typeof body.detail === "string" ? body.detail : "Xatolik yuz berdi. Birozdan keyin qayta urinib ko'ring.";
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
  $("examples-block").hidden = $("empty-mine").hidden = true;
  $("access-form").hidden = false;
  $("access-error").textContent = t(message);
  $("access-code").focus();
}

function showAskForm() {
  $("ask-form").hidden = false;
  showHints();
}

function showHints() {
  const locked = $("ask-form").hidden || $("turns").children.length > 0;
  $("examples-block").hidden = locked || chosen !== "sample";
  $("empty-mine").hidden = locked || chosen !== "mine" || mine.length > 0;
}

function clause({ clause: number, text }) {
  const row = element("div", "clause");
  row.append(element("span", "number", number), element("p", "", keepSums(text)));
  return row;
}

function markCited(sources) {
  cited = sources.map((source) => source.document_id);
  drawDocuments();
  $("documents").querySelector(".cited")?.scrollIntoView({ block: "nearest" });
}

function stateText({ state, bad, size }) {
  if (bad) return t("Xato: {n}", { n: t(state) });
  if (state) return t(state);
  return size ? t("Tayyor, {n}", { n: place(size) }) : t("Tayyor");
}

function drawDocuments() {
  const own = chosen === "mine";
  const list = own ? mine : info?.documents ?? [];
  $("set-mine").setAttribute("aria-pressed", own);
  $("set-sample").setAttribute("aria-pressed", !own);
  const name = own ? t("Mening hujjatlarim") : info?.name ?? "";
  const note = t(own ? "Javob faqat siz yuklagan hujjatlardan olinadi." : info?.note ?? "");
  $("collection-name").textContent = `${name}.`;
  $("collection-note").textContent = $("sheet-note").textContent = note;
  // The list is closed on a phone, so this line also tells how an upload is going.
  const busy = own ? mine.findLast((document) => document.state) : undefined;
  $("picker-name").textContent = name;
  $("picker-count").textContent = busy ? stateText(busy) : t("{n} ta hujjat", { n: list.length });
  $("picker-count").classList.toggle("bad", Boolean(busy?.bad));
  $("documents").replaceChildren(
    ...list.map((document) => {
      const { id, title, bad } = document;
      const name = button(own ? title : readable(title), () => openDocument(id), "name");
      name.disabled = !id;
      name.append(element("small", "", stateText(document)));
      const item = listItem(name);
      item.classList.toggle("cited", cited.includes(id));
      item.classList.toggle("bad", Boolean(bad));
      if (own && (id || bad)) {
        const remove = button("×", () => removeDocument(document), "remove");
        remove.title = t(id ? "Hujjatni o'chirish" : "Xabarni yopish");
        remove.setAttribute("aria-label", `${remove.title}: ${title}`);
        item.append(remove);
      }
      return item;
    }),
  );
}

function choose(collection) {
  chosen = collection;
  drawDocuments();
  showHints();
}

async function removeDocument(document) {
  if (document.id) {
    if (!confirm(t("\"{n}\" o'chirilsinmi?", { n: document.title }))) return;
    try {
      await request(`/api/uploads/${encodeURIComponent(document.id)}`, { method: "DELETE" });
    } catch (error) {
      if (error.status !== 404) return alert(t(error.message)); // 404: it is gone already
    }
  }
  // Its text must not stay in the history of this browser or in the open source pane either.
  if (cited.includes(document.id)) closeSources();
  saveHistory(loadHistory().filter((entry) => !entry.sources?.some((s) => s.document_id === document.id)));
  mine = mine.filter((other) => other !== document);
  choose("mine");
}

let lastUpload = Promise.resolve();

// The server reads one file at a time, so the next one waits for the one before it.
function upload(file, sample = false) {
  const row = { title: file.name, state: "Navbatda…" };
  mine.push(row);
  choose("mine");
  lastUpload = lastUpload.then(() => send(file, row, sample));
}

async function send(file, row, sample) {
  row.state = "O'qilmoqda…";
  drawDocuments();
  try {
    const headers = { "X-Access-Code": accessCode };
    const own = {
      ...headers,
      "Content-Type": "application/octet-stream",
      "X-File-Name": encodeURIComponent(file.name),
      "X-Consent": "yes",
    };
    const saved = sample
      ? await request(`/api/uploads/samples/${encodeURIComponent(file.name)}`, { method: "POST", headers })
      : await request("/api/uploads", { method: "POST", headers: own, body: file });
    delete row.state;
    Object.assign(row, saved);
  } catch (error) {
    if (error.status === 401) {
      mine = mine.filter((other) => other !== row);
      askForCode(error.message);
    }
    Object.assign(row, { state: error.message, bad: true });
  }
  drawDocuments();
  showHints();
}

const loadDocument = (id) => request(`/api/documents/${encodeURIComponent(id)}`);

function sourceItem(source) {
  const box = element("article", "item");
  const quote = element("blockquote");
  const cited = element("p");
  cited.append(element("mark", "", keepSums(source.text)));
  quote.append(cited);

  const around = button(t("Atrofidagi matnni ko'rsatish"), async () => {
    if (quote.children.length > 1) {
      quote.replaceChildren(cited);
      around.textContent = t("Atrofidagi matnni ko'rsatish");
      return;
    }
    around.disabled = true;
    try {
      const { clauses } = await loadDocument(source.document_id);
      const place = clauses.findIndex((item) => item.clause === source.clause);
      const neighbour = (item) =>
        item ? [element("p", "", source.place ? keepSums(item.text) : `${item.clause}. ${keepSums(item.text)}`)] : [];
      quote.replaceChildren(
        ...neighbour(clauses[place - 1]), cited, ...neighbour(clauses[place + 1]),
      );
      around.textContent = t("Faqat kerakli joyni ko'rsatish");
    } catch (error) {
      around.textContent = t(error.message);
    } finally {
      around.disabled = false;
    }
  }, "open");

  box.append(
    element("h3", "", source.place ? source.document : readable(source.document)),
    element("p", "place", source.place ? place(source.place) : t("{n}-band, {date} dan kuchda", { n: source.clause, date: source.effective_date })),
    quote,
    around,
  );
  return box;
}

// The right pane is open only while the visitor looks at sources.
function closeSources() {
  document.body.classList.remove("source-open");
  for (const show of document.querySelectorAll(".show")) show.setAttribute("aria-pressed", "false");
}

function openSources({ question, status, sources }, show) {
  closeSources();
  $("sources-title").textContent = t(status === "conflict" ? "Zid manbalar" : "Manbalar");
  $("sources-for").textContent = question;
  $("sources").replaceChildren(...sources.map(sourceItem));
  show.setAttribute("aria-pressed", "true");
  document.body.classList.add("source-open");
  $("source-pane").scrollTop = 0;
  markCited(sources);
}

function drawTurn(turn, entry) {
  fillTurn(turn, entry);
  closeSources();
  markCited(entry.sources ?? []);
  turn.scrollIntoView({ block: "start" });
}

function fillTurn(turn, entry) {
  turn.entry = entry; // drawn again when the page language changes
  const { question, status, answer = "", sources = [] } = entry;
  const box = element("div", "answer-box");
  box.append(element("p", `status ${status}`, t(STATUS[status])));
  if (answer) box.append(element("p", "answer", keepSums(status === "failed" ? t(answer) : answer)));
  turn.replaceChildren(element("p", "asked", question), box);
  if (sources.length) {
    const label = t("Manbalar: {n} ta", { n: sources.length });
    const show = button(label, () => {
      if (show.getAttribute("aria-pressed") === "true") closeSources();
      else openSources(entry, show);
    }, "show");
    show.setAttribute("aria-pressed", "false");
    box.append(show);
    // Phones have no right pane: the same sources open under the answer.
    const inline = element("details", "inline");
    inline.append(element("summary", "", label), ...sources.map(sourceItem));
    turn.append(inline);
  }
  if (entry.time) turn.dataset.time = entry.time;
}

function addTurn(entry) {
  // A question opened from the history may already be in the chat: show it there.
  const shown = entry.time && $("turns").querySelector(`[data-time="${Number(entry.time)}"]`);
  if (shown) {
    drawTurn(shown, entry);
    return shown;
  }
  const turn = element("section", "turn");
  $("turns").append(turn);
  showHints();
  drawTurn(turn, entry);
  return turn;
}

async function ask(question) {
  const submit = $("ask-button");
  if (submit.disabled) return;
  submit.disabled = true;
  $("question").value = "";
  const turn = addTurn({ question, status: "waiting" });
  try {
    const own = chosen === "mine";
    const { status, answer, sources } = await post("/api/ask", { question, collection: chosen });
    const entry = { question, status, answer, sources, own, time: Date.now() };
    saveHistory([entry, ...loadHistory()].slice(0, HISTORY_LIMIT));
    drawTurn(turn, entry);
  } catch (error) {
    if (!$("question").value) $("question").value = question; // ready to send again
    if (error.status === 401) {
      turn.remove();
      askForCode(error.message);
    } else {
      drawTurn(turn, { question, status: "failed", answer: error.message });
    }
  } finally {
    submit.disabled = false;
  }
}

// History stays in this browser. A private window may refuse storage: the page still works.
function loadHistory() {
  try {
    const saved = JSON.parse(localStorage.getItem(HISTORY_KEY));
    const kept = (entry) => !entry.own || Date.now() - entry.time < OWN_LIFETIME;
    return Array.isArray(saved) ? saved.filter(kept) : [];
  } catch {
    return [];
  }
}

function saveHistory(entries) {
  try {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(entries));
  } catch {
    // Nothing to do: the answer is already on the screen.
  }
}

function formatTime(milliseconds) {
  const time = new Date(milliseconds);
  const two = (number) => String(number).padStart(2, "0");
  const clock = `${two(time.getHours())}:${two(time.getMinutes())}`;
  if (time.toDateString() === new Date().toDateString()) return t("Bugun, {n}", { n: clock });
  return `${two(time.getDate())}.${two(time.getMonth() + 1)}.${time.getFullYear()}, ${clock}`;
}

function showHistory() {
  const entries = loadHistory();
  $("history-empty").hidden = entries.length > 0;
  $("history-clear").hidden = entries.length === 0;
  $("history").replaceChildren(
    ...entries.map((entry) => {
      const item = button("", () => {
        location.hash = "";
        showView(); // now, so that the answer can be scrolled to
        addTurn(entry);
      });
      item.append(
        element("span", "", entry.question),
        element("time", "", formatTime(entry.time)),
        element("span", `status ${entry.status}`, t(STATUS[entry.status])),
      );
      return listItem(item);
    }),
  );
}

function rankingItem(text, count, onClick) {
  const item = listItem(button(text, onClick));
  item.append(element("strong", "", t("{n} ta", { n: count })));
  return item;
}

async function showStats() {
  try {
    const { total, statuses, documents, clauses } = await request("/api/stats");
    const count = (status) => statuses[status] ?? 0;
    $("stats-total").textContent = total
      ? t("Jami {n} ta savol: {answered} tasiga javob topildi, {conflict} tasida hujjatlar zid, {missing} tasi hujjatlarda yo'q.", {
          n: total, answered: count("answered"), conflict: count("conflict"), missing: count("not_found"),
        })
      : t("Bugun hali savol berilmagan.");
    $("stats-tops").hidden = documents.length === 0;
    $("stats-documents").replaceChildren(
      ...documents.map((d) => rankingItem(readable(d.title), d.count, () => openDocument(d.id))),
    );
    $("stats-clauses").replaceChildren(
      ...clauses.map((c) =>
        rankingItem(`${c.clause}. ${keepSums(c.text)}`, c.count, () => openDocument(c.document_id, c.clause)),
      ),
    );
  } catch (error) {
    $("stats-tops").hidden = true;
    $("stats-total").textContent = t(error.message);
  }
}

function showView() {
  const history = location.hash === "#tarix";
  $("ask-view").hidden = history;
  $("history-view").hidden = !history;
  document.body.classList.toggle("history-open", history);
  if (sheet.matches(":popover-open")) sheet.hidePopover();
  document.querySelector(".to-history").setAttribute("aria-current", history ? "page" : "false");
  if (!history) return;
  closeSources();
  scrollTo(0, 0);
  showHistory();
  showStats();
  $("history-heading").focus();
}

async function openDocument(id, citedClause) {
  const body = $("document-body");
  $("document-title").textContent = t("Hujjat ochilmoqda…");
  $("document-date").textContent = "";
  body.replaceChildren();
  $("document").showModal();
  try {
    const { title, effective_date, clauses } = await loadDocument(id);
    const own = !effective_date;
    $("document-title").textContent = own ? title : readable(title);
    $("document-date").textContent = own ? t("Hujjatdan o'qilgan matn") : t("{date} dan kuchda", { date: effective_date });
    let section;
    let cited;
    for (const item of clauses) {
      if (item.section !== section) {
        section = item.section;
        body.append(element("h3", "", section));
      }
      const row = own ? element("p", "clause plain", keepSums(item.text)) : clause(item);
      if (item.clause === citedClause) {
        row.classList.add("cited");
        cited = row;
      }
      body.append(row);
    }
    cited?.scrollIntoView({ block: "center" });
  } catch (error) {
    $("document-title").textContent = t("Hujjat ochilmadi");
    body.append(element("p", "clause", t(error.message)));
  }
}

$("access-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  accessCode = $("access-code").value.trim();
  try {
    await post("/api/access");
    sessionStorage.setItem(CODE_KEY, accessCode);
    $("access-form").hidden = true;
    showAskForm();
    $("question").focus();
  } catch (error) {
    $("access-error").textContent = t(error.message);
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

$("sources-close").addEventListener("click", () => {
  const show = document.querySelector('.show[aria-pressed="true"]');
  closeSources();
  show?.focus();
});

function labelThemeButton() {
  const dark = document.documentElement.dataset.theme === "dark";
  $("theme").title = t(dark ? "Yorug' rejimga o'tish" : "Qorong'i rejimga o'tish");
  $("theme").setAttribute("aria-label", $("theme").title);
}

$("theme").addEventListener("click", () => {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = theme;
  labelThemeButton();
  try {
    localStorage.setItem("manba-theme", theme);
  } catch {
    // The choice lasts until the page is closed.
  }
});

// Answers are not translated: they are in the language of the question.
$("language").addEventListener("change", () => {
  setLanguage($("language").value);
  drawTexts();
});

function drawTexts() {
  labelThemeButton();
  closeSources();
  drawUploadWindow();
  drawDocuments();
  for (const turn of $("turns").children) fillTurn(turn, turn.entry);
  $("access-error").textContent = "";
  if (!$("history-view").hidden) {
    showHistory();
    showStats();
  }
}

$("history-clear").addEventListener("click", () => {
  if (!confirm(t("Shu brauzerdagi savollar tarixi o'chirilsinmi?"))) return;
  localStorage.removeItem(HISTORY_KEY);
  showHistory();
});

$("set-mine").addEventListener("click", () => choose("mine"));
$("set-sample").addEventListener("click", () => choose("sample"));

function openUploadWindow() {
  if (info?.uploads === "off") return alert(t("Hujjat yuklash bu saytda hali yoqilmagan."));
  if (!$("access-form").hidden) return askForCode("Avval kirish kodini kiriting.");
  $("upload-form").reset();
  $("upload-send").disabled = true;
  for (const choice of $("sample-files").querySelectorAll("button")) {
    choice.disabled = mine.some((document) => document.title === choice.dataset.name && !document.bad);
  }
  $("upload-window").showModal();
}
$("upload-open").addEventListener("click", openUploadWindow);
$("upload-plus").addEventListener("click", openUploadWindow);
$("upload-sheet").addEventListener("click", () => {
  sheet.hidePopover(); // first, so that a request for the access code is not hidden behind it
  openUploadWindow();
});
$("upload-cancel").addEventListener("click", () => $("upload-window").close());
$("upload-form").addEventListener("change", () => {
  $("upload-send").disabled = !($("upload-agree").checked && $("upload-file").files.length);
});
$("upload-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const [file] = $("upload-file").files;
  if (!file || !$("upload-agree").checked) return;
  $("upload-window").close();
  location.hash = "";
  upload(file);
});

function drawUploadWindow() {
  if (!info) return;
  $("upload-notice").textContent = t(
    info.uploads === "test"
      ? "Sinov rejimi: bepul xizmatda Google bu matndan foydalanishi mumkin, shuning uchun faqat o'ylab topilgan hujjat yuklang."
      : info.uploads === "free"
      ? "Sayt bepul rejada ishlaydi: Google bu matndan o'z mahsulotlarini yaxshilash uchun foydalanishi va uni odamlar o'qishi mumkin. Maxfiy yoki shaxsiy ma'lumotli hujjat yuklamang."
      : "Maxfiy yoki shaxsiy ma'lumotli hujjat yuklamang.",
  );
  const onlySamples = info.uploads === "samples";
  $("own-file").hidden = $("upload-send").hidden = onlySamples;
  $("sample-note").textContent = t(
    onlySamples
      ? "Bu fayllar o'ylab topilgan. O'z faylingizni yuklash bu saytda o'chiq: bepul rejada Google matndan foydalanishi mumkin."
      : "Bu fayllar o'ylab topilgan.",
  );
  $("sample-files").querySelector("ul").replaceChildren(
    ...info.sample_files.map(({ name, question }) => {
      const choice = button(name, () => {
        $("upload-window").close();
        location.hash = "";
        upload({ name }, true);
      });
      choice.dataset.name = name;
      choice.append(element("small", "", t("Masalan: {n}", { n: question })));
      return listItem(choice);
    }),
  );
}

addEventListener("hashchange", showView);

$("language").value = language;
labelThemeButton();
try {
  // Not awaited: a slow database must not hold back the sample documents. New uploads wait for
  // it, because the answer also brings the cookie that makes them this visitor's.
  lastUpload = request("/api/uploads").then(
    (saved) => {
      mine = [...saved, ...mine];
      const untouched = !$("turns").children.length && !$("question").value;
      choose(saved.length && untouched ? "mine" : chosen);
    },
    (error) => addTurn({ question: "", status: "failed", answer: error.message }),
  );
  info = await request("/api/collection");
  $("set-sample").textContent = info.name;
  $("examples").append(
    ...info.examples.map((question) => listItem(button(question, () => ask(question)))),
  );
  drawUploadWindow();
  choose(mine.length ? "mine" : "sample");
  saveHistory(loadHistory()); // forgets expired answers from uploaded documents
  if (info.code_required && !accessCode) askForCode();
  else showAskForm();
} catch (error) {
  addTurn({ question: "", status: "failed", answer: error.message });
}
showView();
