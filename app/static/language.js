// The page language. The Uzbek text is the key, so messages from the server are translated too.
import texts from "./texts.js";

const KEY = "manba-language";
const ATTRIBUTES = ["aria-label", "title", "placeholder"];
const PLACES = [
  "{n}-sahifa", "{n}-qator", "{n}-xatboshi", "\"{n}\" bo'limi",
  "{n} sahifa", "{n} qator", "{n} xatboshi", "{n} bo'lim",
].map((key) => [key, new RegExp(`^${key.replace("{n}", "(.+)")}$`)]);

export let language = "uz";

/** t("Manbalar: {n} ta", { n: 2 }). A text without a translation stays Uzbek. */
export function t(text, values = {}) {
  const found = texts[language]?.[text] ?? text;
  return found.replace(/\{(\w+)\}/g, (_, name) => values[name]);
}

/** "4-sahifa" and "3 sahifa" come from the server; the name of a section is not translated. */
export function place(text) {
  for (const [key, pattern] of PLACES) {
    const match = text.match(pattern);
    if (match) return t(key, { n: match[1] });
  }
  return text;
}

// The texts written in index.html, remembered before the page adds its own.
const written = [];
const walker = document.createTreeWalker(document.documentElement, NodeFilter.SHOW_TEXT);
while (walker.nextNode()) {
  const node = walker.currentNode;
  const text = node.data.trim();
  if (text && !node.parentElement.closest("script, style, noscript")) {
    written.push((translate) => { node.data = node.data.replace(node.data.trim(), () => translate(text)); });
  }
}
for (const name of ATTRIBUTES) {
  for (const node of document.querySelectorAll(`[${name}]`)) {
    const text = node.getAttribute(name);
    written.push((translate) => node.setAttribute(name, translate(text)));
  }
}

export function setLanguage(name) {
  language = name === "uz" || texts[name] ? name : "uz";
  document.documentElement.lang = language;
  for (const write of written) write(t);
  try {
    localStorage.setItem(KEY, language);
  } catch {
    // The choice lasts until the page is closed.
  }
}

try {
  setLanguage(localStorage.getItem(KEY) ?? "uz");
} catch {
  // Storage is blocked: stay in Uzbek.
}
