"use strict";

const purchaseStatusLabels = {
  needed: "Нужно купить",
  ordered: "Заказано",
  in_transit: "В пути",
  received: "Получено",
  verified: "Проверено",
};

const printStatusLabels = {
  not_ready: "Не готово",
  ready: "Готово к печати",
  sent: "Отправлено",
  printing: "Печатается",
  printed: "Напечатано",
  verified: "Проверено",
  reprint: "Перепечатать",
};

const printTransitions = {
  not_ready: ["ready"],
  ready: ["sent"],
  sent: ["printing"],
  printing: ["printed"],
  printed: ["verified", "reprint"],
  verified: ["reprint"],
  reprint: ["ready"],
};

const purchaseTransitions = {
  needed: ["ordered"],
  ordered: ["needed", "in_transit"],
  in_transit: ["ordered", "received"],
  received: ["in_transit", "verified"],
  verified: ["received"],
};

const productionPrintStatuses = new Set(["ready", "sent", "printing", "printed", "verified"]);
const queryToken = new URLSearchParams(location.search).get("token");
const accessToken = queryToken || sessionStorage.getItem("harveyPanelToken");
if (queryToken) {
  sessionStorage.setItem("harveyPanelToken", queryToken);
  history.replaceState(null, "", `${location.pathname}${location.hash}`);
}

const viewTitles = {
  today: "Сегодня",
  purchases: "Покупки",
  prints: "Печать",
  stages: "Этапы",
};

const money = new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 0 });
let state = null;
let currentView = location.hash.slice(1) in viewTitles ? location.hash.slice(1) : "today";
let saving = false;
let toastTimer = null;

function byId(id) {
  return document.getElementById(id);
}

function element(tag, className, text) {
  const result = document.createElement(tag);
  if (className) result.className = className;
  if (text !== undefined) result.textContent = text;
  return result;
}

function field(labelText, control) {
  const label = element("label");
  label.append(element("span", "", labelText), control);
  return label;
}

function formatRub(value) {
  return `${money.format(value)} ₽`;
}

function showToast(message, isError = false) {
  const toast = byId("toast");
  clearTimeout(toastTimer);
  toast.textContent = message;
  toast.classList.toggle("error", isError);
  toast.hidden = false;
  toastTimer = setTimeout(() => {
    toast.hidden = true;
  }, 4800);
}

function setSync(mode, text) {
  const saveState = byId("saveState");
  saveState.classList.toggle("busy", mode === "busy");
  saveState.classList.toggle("error", mode === "error");
  saveState.querySelector("span").textContent = text;
  byId("sideSync").textContent = text;
}

async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (options.body) headers["Content-Type"] = "application/json";
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`;
  const response = await fetch(path, {
    ...options,
    headers,
  });
  const payload = await response.json().catch(() => ({ error: `Ошибка сервера: ${response.status}` }));
  if (!response.ok) throw new Error(payload.error || `Ошибка запроса: ${response.status}`);
  return payload;
}

function updateNavigation() {
  document.querySelectorAll(".nav-button").forEach((button) => {
    if (button.dataset.view === currentView) {
      button.setAttribute("aria-current", "page");
    } else {
      button.removeAttribute("aria-current");
    }
  });
  document.querySelectorAll("[data-panel]").forEach((panel) => {
    panel.hidden = panel.dataset.panel !== currentView;
  });
  byId("viewTitle").textContent = viewTitles[currentView];
  document.title = `${viewTitles[currentView]} — Harvey OS`;
}

function switchView(view) {
  if (!(view in viewTitles)) return;
  if (location.hash === `#${view}`) {
    currentView = view;
    render();
  } else {
    location.hash = view;
  }
  byId("main").focus({ preventScroll: true });
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function render() {
  updateNavigation();
  if (!state) return;
  if (currentView === "today") renderToday();
  if (currentView === "purchases") renderPurchases();
  if (currentView === "prints") renderPrints();
  if (currentView === "stages") renderStages();
}

function stageIsAvailable(stage) {
  return stage.depends_on.every((id) => state.stages.find((item) => item.id === id)?.done);
}

function nextStage() {
  return state.stages.find((stage) => !stage.done && stageIsAvailable(stage));
}

function progressCard(title, value, total, caption) {
  const card = element("article", "progress-card");
  const top = element("div", "progress-top");
  top.append(element("span", "", title), element("strong", "", `${value}/${total}`));
  const track = element("div", "progress-track");
  track.setAttribute("role", "progressbar");
  track.setAttribute("aria-label", title);
  track.setAttribute("aria-valuemin", "0");
  track.setAttribute("aria-valuemax", String(total));
  track.setAttribute("aria-valuenow", String(value));
  const bar = element("i");
  bar.style.width = `${total ? Math.round(value / total * 100) : 0}%`;
  track.append(bar);
  card.append(top, track, element("small", "", caption));
  return card;
}

function attentionItem(index, title, description) {
  const item = element("article", "attention-item");
  const copy = element("div");
  copy.append(element("strong", "", title), element("p", "", description));
  item.append(element("span", "attention-index", String(index).padStart(2, "0")), copy);
  return item;
}

function renderToday() {
  const next = nextStage();
  byId("todayHeading").textContent = next ? next.title : "Все этапы завершены";
  byId("heroDescription").textContent = next
    ? next.description
    : "Маршрут пройден. Экспортируйте JSON, чтобы сохранить итоговое состояние проекта.";
  byId("heroButton").textContent = next ? "Открыть текущий этап" : "Посмотреть этапы";
  const verifiedPurchases = state.purchases.filter((item) => item.status === "verified").length;
  const verifiedPrints = state.prints.filter((item) => item.status === "verified").length;
  const doneStages = state.stages.filter((stage) => stage.done).length;
  const progress = byId("progressGrid");
  progress.replaceChildren(
    progressCard("Покупки", verifiedPurchases, state.purchases.length, "Позиций получено и проверено"),
    progressCard("Печать", verifiedPrints, state.prints.length, "Деталей и комплектов проверено"),
    progressCard("Этапы", doneStages, state.stages.length, "Этапов маршрута завершено"),
  );
  const attention = [];
  state.purchases
    .filter((item) => item.status === "received" && item.received_qty === null)
    .forEach((item) => attention.push({
      title: `Уточнить количество: ${item.name}`,
      description: "Позиция отмечена полученной, но фактическое количество пока неизвестно.",
    }));
  attention.push({
    title: "Проверить продавца INA226",
    description: "У выбранного предложения низкий рейтинг. Перед заказом проверьте отзывы и исполнение R010.",
  });
  attention.push({
    title: "Сверить габариты pHAT",
    description: "Проверьте размеры платы и посадочное место в компоновке до заказа набора.",
  });
  const list = byId("attentionList");
  list.replaceChildren(...attention.map((item, index) => attentionItem(index + 1, item.title, item.description)));
  byId("attentionCount").textContent = `${attention.length} заметки`;
}

function populatePurchaseFilters() {
  const categoryFilter = byId("purchaseCategoryFilter");
  const selected = categoryFilter.value || "all";
  const categories = [...new Set(state.purchases.map((item) => item.category))].sort((a, b) => a.localeCompare(b, "ru"));
  const allOption = element("option", "", "Все категории");
  allOption.value = "all";
  const options = categories.map((category) => {
    const option = element("option", "", category);
    option.value = category;
    return option;
  });
  categoryFilter.replaceChildren(allOption, ...options);
  categoryFilter.value = categories.includes(selected) ? selected : "all";
}

function statusSelect(statuses, current, allowedStatuses) {
  const select = document.createElement("select");
  Object.entries(statuses).forEach(([value, label]) => {
    const option = element("option", "", label);
    option.value = value;
    option.disabled = !allowedStatuses.includes(value);
    select.append(option);
  });
  select.value = current;
  return select;
}

function printStatusHint(item, modelsDone) {
  if (["not_ready", "reprint"].includes(item.status) && !modelsDone) {
    return "Следующий шаг «Готово к печати» откроется после этапа «Модели»";
  }
  const next = printTransitions[item.status]
    .map((status) => `«${printStatusLabels[status]}»`)
    .join(" или ");
  return item.status === "verified" ? `Допустимый переход: ${next}` : `Следующий шаг: ${next}`;
}

function quantityInput(value, labelText) {
  const input = document.createElement("input");
  input.type = "number";
  input.min = "0";
  input.step = "1";
  input.inputMode = "numeric";
  input.placeholder = "уточнить";
  input.value = value === null ? "" : String(value);
  input.setAttribute("aria-label", labelText);
  return input;
}

function notesInput(value, placeholder = "Заметка к позиции") {
  const textarea = document.createElement("textarea");
  textarea.maxLength = 1000;
  textarea.rows = 2;
  textarea.placeholder = placeholder;
  textarea.value = value;
  return textarea;
}

function readQuantity(input, label) {
  if (!input.value.trim()) return null;
  const value = Number(input.value);
  if (!Number.isInteger(value) || value < 0) throw new Error(`«${label}»: введите целое число не меньше нуля или оставьте поле пустым`);
  return value;
}

function saveButton() {
  const button = element("button", "save-button", "Сохранить");
  button.type = "submit";
  button.dataset.save = "true";
  return button;
}

async function performSave(button, request, successMessage) {
  if (saving) return;
  saving = true;
  const originalText = button.textContent;
  button.disabled = true;
  button.textContent = "Сохранение…";
  byId("refreshButton").disabled = true;
  byId("exportButton").disabled = true;
  setSync("busy", "Сохранение…");
  let failed = false;
  try {
    const updated = await request();
    state = updated;
    render();
    showToast(successMessage);
  } catch (error) {
    failed = true;
    showToast(error.message || "Не удалось сохранить изменения", true);
  } finally {
    saving = false;
    if (button.isConnected) {
      button.disabled = false;
      button.textContent = originalText;
    }
    byId("refreshButton").disabled = false;
    byId("exportButton").disabled = false;
    setSync(failed ? "error" : "ready", failed ? "Ошибка сохранения" : "Синхронизировано");
  }
}

function purchaseCard(item) {
  const card = element("article", "purchase-card");
  const head = element("div", "card-head");
  head.append(element("h3", "", item.name), element("span", "category-badge", item.category));
  const meta = element("div", "card-meta");
  meta.append(element("span", "", `Нужно: ${item.required} ${item.unit}`));
  const price = item.price_rub === null ? "Цена не указана" : `${formatRub(item.price_rub)} за ${item.unit}`;
  meta.append(element("span", "", price));
  const source = element("div", "source-row");
  if (item.url) {
    const marketplace = item.url.includes("wildberries") ? "Wildberries"
      : item.url.includes("ali") ? "AliExpress" : "Ozon";
    const label = item.link_kind === "actual_order"
      ? "Ссылка на мой фактический заказ"
      : `Открыть вариант на ${marketplace}`;
    const link = element("a", "", label);
    link.href = item.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    source.append(link);
  } else {
    source.textContent = `Текст для поиска: ${item.search}`;
  }
  const form = document.createElement("form");
  form.noValidate = true;
  const fields = element("div", "fields-grid");
  const allowedStatuses = [item.status, ...purchaseTransitions[item.status]];
  const status = statusSelect(purchaseStatusLabels, item.status, allowedStatuses);
  const ordered = quantityInput(item.ordered_qty, `Заказано: ${item.name}`);
  const received = quantityInput(item.received_qty, `Получено: ${item.name}`);
  const notes = notesInput(item.notes);
  fields.append(
    field("Статус", status),
    field("Заказано", ordered),
    field("Получено, уточнить при неизвестном", received),
  );
  const notesLabel = field("Примечания", notes);
  notesLabel.classList.add("notes-field");
  fields.append(notesLabel);
  const footer = element("div", "card-footer");
  footer.append(element("span", "field-hint", "Пустое количество означает «уточнить»"), saveButton());
  form.append(fields, footer);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const button = form.querySelector("[data-save]");
    let payload;
    try {
      payload = {
        status: status.value,
        ordered_qty: readQuantity(ordered, "Заказано"),
        received_qty: readQuantity(received, "Получено"),
        notes: notes.value,
      };
    } catch (error) {
      showToast(error.message, true);
      return;
    }
    performSave(
      button,
      () => api(`/api/purchases/${encodeURIComponent(item.id)}`, {
        method: "PATCH",
        headers: { "If-Match": String(item.revision) },
        body: JSON.stringify(payload),
      }),
      `Сохранено: ${item.name}`,
    );
  });
  card.append(head, meta, source, form);
  return card;
}

function renderPurchases() {
  populatePurchaseFilters();
  const knownCost = state.purchases.reduce((sum, item) => (
    item.price_rub === null ? sum : sum + item.price_rub * item.required
  ), 0);
  byId("knownCost").textContent = formatRub(knownCost);
  const query = byId("purchaseSearch").value.trim().toLocaleLowerCase("ru");
  const status = byId("purchaseStatusFilter").value;
  const category = byId("purchaseCategoryFilter").value;
  const filtered = state.purchases.filter((item) => {
    const haystack = `${item.name} ${item.category} ${item.search} ${item.notes}`.toLocaleLowerCase("ru");
    return (!query || haystack.includes(query))
      && (status === "all" || item.status === status)
      && (category === "all" || item.category === category);
  });
  byId("purchaseListMeta").textContent = `Показано ${filtered.length} из ${state.purchases.length} позиций`;
  const list = byId("purchaseList");
  if (filtered.length) {
    list.replaceChildren(...filtered.map(purchaseCard));
  } else {
    list.replaceChildren(element("div", "empty-state", "Ничего не найдено. Измените запрос или сбросьте фильтры."));
  }
}

function printCard(item, modelsDone) {
  const card = element("article", "print-card");
  const head = element("div", "card-head");
  head.append(element("h3", "", item.name), element("span", "material-label", item.material));
  const meta = element("div", "card-meta");
  meta.append(element("span", "", `Количество: ${item.qty} шт.`));
  const path = element("div", "stl-path", item.stl);
  path.title = "Путь к STL на локальном диске";
  const form = document.createElement("form");
  form.noValidate = true;
  const fields = element("div", "fields-grid");
  const nextStatuses = printTransitions[item.status]
    .filter((value) => modelsDone || !productionPrintStatuses.has(value));
  const allowedStatuses = [item.status, ...nextStatuses];
  const status = statusSelect(printStatusLabels, item.status, allowedStatuses);
  const notes = notesInput(item.notes, "Параметры печати, дефекты, замечания");
  fields.append(field("Статус", status), field("Примечания", notes));
  const footer = element("div", "card-footer");
  footer.append(element("span", "field-hint", printStatusHint(item, modelsDone)), saveButton());
  form.append(fields, footer);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const payload = { status: status.value, notes: notes.value };
    performSave(
      form.querySelector("[data-save]"),
      () => api(`/api/prints/${encodeURIComponent(item.id)}`, {
        method: "PATCH",
        headers: { "If-Match": String(item.revision) },
        body: JSON.stringify(payload),
      }),
      `Сохранено: ${item.name}`,
    );
  });
  card.append(head, meta, path, form);
  return card;
}

function renderPrints() {
  const modelsDone = state.stages.find((stage) => stage.id === "models")?.done === true;
  const gate = byId("printGate");
  gate.classList.toggle("open", modelsDone);
  gate.textContent = modelsDone
    ? "Этап «Модели» завершён. Детали можно переводить в статус «Готово к печати»."
    : "Производственные статусы печати заблокированы до завершения этапа «Модели». Примечания доступны.";
  byId("printList").replaceChildren(...state.prints.map((item) => printCard(item, modelsDone)));
}

function stageBlockReason(stage) {
  if (stage.done) return "";
  if (stage.id === "procurement") {
    const blockers = state.purchases.filter((item) => item.bench_required > 0
      && (item.status !== "verified" || item.received_qty === null || item.received_qty < item.bench_required));
    return blockers.length ? `Для стенда ещё нужно: ${blockers.map((item) => item.name).join(", ")}` : "";
  }
  if (stage.id === "printing") {
    const remaining = state.prints.filter((item) => item.status !== "verified").length;
    return remaining ? `Осталось получить и проверить детали: ${remaining}` : "";
  }
  return "";
}

function stageCard(stage, index, current) {
  const available = stageIsAvailable(stage);
  const blockReason = stageBlockReason(stage);
  const card = element("article", "stage-card");
  card.classList.toggle("done", stage.done);
  card.classList.toggle("current", current);
  const number = element("span", "stage-number", String(index + 1).padStart(2, "0"));
  const copy = element("div", "stage-copy");
  const titleRow = element("div", "stage-title-row");
  const status = stage.done ? "Завершено" : current ? "Текущий этап" : available ? "Доступно" : "Ожидает зависимостей";
  titleRow.append(element("h3", "", stage.title), element("span", "status-badge", status));
  copy.append(titleRow, element("p", "", stage.description));
  if (stage.depends_on.length) {
    const dependencies = stage.depends_on
      .map((id) => state.stages.find((item) => item.id === id)?.title)
      .filter(Boolean)
      .join(", ");
    copy.append(element("small", "", `Зависит от: ${dependencies}`));
  }
  if (blockReason) copy.append(element("small", "", blockReason));
  if (stage.done && index < state.stages.length - 1) {
    copy.append(element("small", "", "При переоткрытии последующие этапы вернутся в ожидание."));
  }
  const button = element("button", `stage-button${stage.done ? " reopen" : ""}`, stage.done ? "Переоткрыть" : "Завершить этап");
  button.type = "button";
  button.dataset.save = "true";
  button.disabled = !stage.done && (!available || Boolean(blockReason));
  button.addEventListener("click", () => {
    const payload = { done: !stage.done };
    performSave(
      button,
      () => api(`/api/stages/${encodeURIComponent(stage.id)}`, {
        method: "PATCH",
        headers: { "If-Match": String(stage.revision) },
        body: JSON.stringify(payload),
      }),
      stage.done ? `Этап открыт: ${stage.title}` : `Этап завершён: ${stage.title}`,
    );
  });
  card.append(number, copy, button);
  return card;
}

function renderStages() {
  const done = state.stages.filter((stage) => stage.done).length;
  byId("stagePercent").textContent = `${Math.round(done / state.stages.length * 100)}%`;
  const next = nextStage();
  byId("stageTimeline").replaceChildren(...state.stages.map((stage, index) => (
    stageCard(stage, index, next?.id === stage.id)
  )));
}

async function loadState(announce = false) {
  if (saving) {
    showToast("Дождитесь завершения сохранения", true);
    return;
  }
  byId("refreshButton").disabled = true;
  setSync("busy", "Обновление…");
  try {
    state = await api("/api/state");
    render();
    setSync("ready", "Синхронизировано");
    if (announce) showToast("Данные обновлены из data.json");
  } catch (error) {
    setSync("error", "Нет соединения");
    showToast(error.message || "Не удалось загрузить состояние", true);
    if (!state) {
      byId("todayHeading").textContent = "Не удалось загрузить проект";
      byId("heroDescription").textContent = "Проверьте, что локальный сервер запущен, и нажмите «Обновить».";
    }
  } finally {
    byId("refreshButton").disabled = false;
  }
}

async function exportState() {
  if (saving) return;
  const button = byId("exportButton");
  button.disabled = true;
  try {
    const latest = await api("/api/state");
    const blob = new Blob([`${JSON.stringify(latest, null, 2)}\n`], { type: "application/json;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `harvey-state-${new Date().toISOString().slice(0, 10)}.json`;
    document.body.append(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    showToast("Актуальный JSON экспортирован");
  } catch (error) {
    showToast(error.message || "Не удалось экспортировать JSON", true);
  } finally {
    button.disabled = false;
  }
}

Object.entries(purchaseStatusLabels).forEach(([value, label]) => {
  const option = element("option", "", label);
  option.value = value;
  byId("purchaseStatusFilter").append(option);
});

document.querySelectorAll(".nav-button").forEach((button) => {
  button.addEventListener("click", () => switchView(button.dataset.view));
});

window.addEventListener("hashchange", () => {
  currentView = location.hash.slice(1) in viewTitles ? location.hash.slice(1) : "today";
  render();
});

byId("heroButton").addEventListener("click", () => switchView("stages"));
byId("refreshButton").addEventListener("click", () => loadState(true));
byId("exportButton").addEventListener("click", exportState);
byId("purchaseSearch").addEventListener("input", renderPurchases);
byId("purchaseStatusFilter").addEventListener("change", renderPurchases);
byId("purchaseCategoryFilter").addEventListener("change", renderPurchases);

render();
loadState();
