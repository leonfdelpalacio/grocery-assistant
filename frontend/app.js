const $ = (s) => document.querySelector(s);
const cfg = {
  get apiUrl() { return (localStorage.getItem("apiUrl") || "").replace(/\/$/, ""); },
  get token() { return localStorage.getItem("token") || ""; },
};

async function api(path, opts = {}) {
  if (!cfg.apiUrl) throw new Error("Configura la URL del backend en Ajustes");
  const headers = { "Content-Type": "application/json" };
  if (cfg.token) headers.Authorization = `Bearer ${cfg.token}`;
  const res = await fetch(cfg.apiUrl + path, { ...opts, headers });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.status === 204 ? null : res.json();
}

function setStatus(ok, text) {
  const el = $("#status");
  el.textContent = text;
  el.className = `status ${ok ? "ok" : "err"}`;
}

async function refresh() {
  try {
    await api("/health");
    setStatus(true, "online");
    const items = await api("/api/pantry");
    $("#items").replaceChildren(...items.map(renderItem));
  } catch (e) {
    setStatus(false, "offline");
    console.warn(e);
  }
}

function renderItem(item) {
  const li = document.createElement("li");
  li.textContent = `${item.name} — ${item.quantity} ${item.unit}`;
  const del = document.createElement("button");
  del.textContent = "✕";
  del.onclick = async () => { await api(`/api/pantry/${item.id}`, { method: "DELETE" }); refresh(); };
  li.append(del);
  return li;
}

$("#add-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  data.quantity = Number(data.quantity);
  try {
    await api("/api/pantry", { method: "POST", body: JSON.stringify(data) });
    e.target.reset();
    refresh();
  } catch (err) { alert(err.message); }
});

const settingsForm = $("#settings-form");
settingsForm.apiUrl.value = cfg.apiUrl;
settingsForm.token.value = cfg.token;
settingsForm.addEventListener("submit", (e) => {
  e.preventDefault();
  localStorage.setItem("apiUrl", settingsForm.apiUrl.value.trim());
  localStorage.setItem("token", settingsForm.token.value.trim());
  $("#settings").open = false;
  refresh();
});

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");
if (!cfg.apiUrl) $("#settings").open = true;
refresh();
