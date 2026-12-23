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
    const [items, forecast] = await Promise.all([api("/api/pantry"), api("/api/forecast")]);
    $("#items").replaceChildren(...items.map(renderItem));
    $("#forecast").replaceChildren(...forecast.map(renderForecast));
    $("#forecast-section").hidden = forecast.length === 0;
  } catch (e) {
    setStatus(false, "offline");
    console.warn(e);
  }
}

function dueLabel(days) {
  if (days < 0) return days === -1 ? "hace 1 día" : `hace ${-days} días`;
  if (days === 0) return "hoy";
  return days === 1 ? "mañana" : `en ${days} días`;
}

function renderForecast(entry) {
  const li = document.createElement("li");
  if (entry.days_until < 0) li.classList.add("overdue");
  else if (entry.days_until <= 2) li.classList.add("soon");
  const name = document.createElement("span");
  name.className = "name";
  name.textContent = entry.name;
  const due = document.createElement("span");
  due.className = "due";
  due.textContent = dueLabel(entry.days_until);
  due.title = `Cada ~${Math.round(entry.interval_days)} días`;
  li.append(name, due);
  return li;
}

function button(label, className, onClick) {
  const b = document.createElement("button");
  b.textContent = label;
  b.className = className;
  b.onclick = async () => {
    try { await onClick(); } catch (err) { alert(err.message); }
    refresh();
  };
  return b;
}

function setQuantity(item, quantity) {
  return api(`/api/pantry/${item.id}`, {
    method: "PATCH",
    body: JSON.stringify({ quantity: Math.max(0, quantity) }),
  });
}

async function deleteItem(item) {
  if (!confirm(`¿Eliminar ${item.name}?`)) return;
  await api(`/api/pantry/${item.id}`, { method: "DELETE" });
}

function renderItem(item) {
  const li = document.createElement("li");
  const label = document.createElement("span");
  label.className = "name";
  label.textContent = item.name;
  const qty = document.createElement("span");
  qty.className = "qty";
  qty.textContent = `${item.quantity} ${item.unit}`;
  const decrement = button("−", "step", () => setQuantity(item, item.quantity - 1));
  decrement.disabled = item.quantity <= 0;
  li.append(
    label,
    decrement,
    qty,
    button("+", "step", () => setQuantity(item, item.quantity + 1)),
    button("✕", "delete", () => deleteItem(item)),
  );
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
