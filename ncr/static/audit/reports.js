const view = selectReportTab();
document.title = document.getElementById("view-title").textContent + " | Audit Log | NCR & CAPA";
const endpoint = "/api/v1/reports/audit";
const filters = document.querySelector(".audit-filters");
const search = document.getElementById("search");
const actor = document.getElementById("actor");
const statusFilter = document.getElementById("status");
const fromDate = document.getElementById("from");
const toDate = document.getElementById("to");
const clear = document.getElementById("clear");
const error = document.getElementById("audit-error");
const previous = document.getElementById("previous");
const next = document.getElementById("next");
const exportButton = document.getElementById("export");
const historyDialog = document.getElementById("history");
const timeline = document.getElementById("timeline");
const historyMessage = document.getElementById("history-message");
const retry = document.getElementById("retry");
const localTime = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "medium" });
document.getElementById("zone").textContent =
    "Dates and times in " + localTime.resolvedOptions().timeZone + " · CSV timestamps in UTC";
let page = 1;
let requestId = 0;
let historyId = 0;
let timer;

function statusName(value) {
    return value === "capa_open" ? "CAPA open" : formatLabel(value);
}

function transition(entry) {
    const text = document.createElement("span");
    text.className = "transition";
    for (const value of [entry.from_status, entry.to_status]) {
        const badge = document.createElement("span");
        badge.className = "report-status";
        badge.dataset.status = value;
        badge.textContent = statusName(value);
        if (text.childElementCount) text.append(" → ");
        text.append(badge);
    }
    return text;
}

function performer(entry) {
    return entry.actor_name ? entry.actor + " · " + entry.actor_name : entry.actor;
}

function timelineEntry(entry) {
    const item = document.createElement("li");
    const heading = document.createElement("strong");
    heading.textContent = entry.entity.toUpperCase();
    const change = transition(entry);
    change.prepend(heading);
    const who = document.createElement("small");
    who.textContent = localTime.format(new Date(entry.at)) + " · " + performer(entry);
    item.append(change, who);
    if (entry.entity === "capa") {
        const id = document.createElement("small");
        id.textContent = "CAPA ID " + entry.entity_id;
        item.append(id);
    }
    return item;
}

async function openHistory(entry) {
    const id = ++historyId;
    document.getElementById("history-title").textContent = "Activity History · " + (entry.item_id || "NCR");
    document.getElementById("history-ncr").textContent = "NCR ID " + entry.ncr_id;
    timeline.replaceChildren();
    historyMessage.textContent = "Loading history…";
    retry.hidden = true;
    if (!historyDialog.open) historyDialog.showModal();
    historyDialog.scrollTop = 0;
    try {
        const entries = await fetchReports(endpoint + "/" + encodeURIComponent(entry.ncr_id));
        if (id !== historyId) return;
        timeline.replaceChildren(...entries.map(timelineEntry));
        historyMessage.textContent = entries.length ? "Oldest first · " + localTime.resolvedOptions().timeZone
            : "No status changes recorded for this NCR.";
    } catch {
        if (id !== historyId) return;
        historyMessage.textContent = "Could not load this history.";
        retry.hidden = false;
        retry.onclick = () => openHistory(entry);
    }
}

historyDialog.querySelector(".close-dialog").addEventListener("click", () => historyDialog.close());

function auditRow(entry) {
    const row = reportTemplate.content.cloneNode(true);
    const time = row.querySelector("time");
    time.dateTime = entry.at;
    time.textContent = localTime.format(new Date(entry.at));
    row.querySelector(".item").textContent = entry.item_id || "Unavailable";
    const entity = row.querySelector(".entity");
    entity.dataset.entity = entry.entity;
    entity.textContent = entry.entity.toUpperCase();
    row.querySelector(".transition").replaceWith(transition(entry));
    row.querySelector(".actor").textContent = entry.actor;
    const details = row.querySelector("dl");
    function line(label, value) {
        const term = document.createElement("dt");
        const description = document.createElement("dd");
        term.textContent = label;
        description.textContent = value;
        details.append(term, description);
    }
    line("Audit ID", entry.id);
    line("NCR ID", entry.ncr_id || "Unavailable");
    if (entry.entity === "capa") line("CAPA ID", entry.entity_id);
    line("Previous status", statusName(entry.from_status));
    line("New status", statusName(entry.to_status));
    line("Performed by", performer(entry));
    line("Timestamp (UTC)", entry.at);
    const button = row.querySelector("button");
    button.hidden = !entry.ncr_id;
    button.addEventListener("click", () => openHistory(entry));
    return row;
}

function parameters() {
    const params = new URLSearchParams({ entity: view });
    if (search.value.trim()) params.set("q", search.value.trim());
    if (actor.value) params.set("actor", actor.value);
    if (statusFilter.value) params.set("status", statusFilter.value);
    if (fromDate.value) params.set("start", new Date(fromDate.value + "T00:00").toISOString());
    if (toDate.value) {
        const end = new Date(toDate.value + "T00:00");
        end.setDate(end.getDate() + 1);
        params.set("end", end.toISOString());
    }
    return params;
}

function populate(select, values, label) {
    const selected = select.value;
    select.length = 1;
    for (const value of values) select.add(new Option(label(value), value));
    if (values.includes(selected)) select.value = selected;
}

function display(data) {
    page = data.page;
    populate(actor, data.actors, value => value);
    populate(statusFilter, data.statuses, statusName);
    reportCount.textContent = data.total;
    reportRows.replaceChildren(...data.entries.map(auditRow));
    reportList.hidden = !data.total;
    listMessage.textContent = data.total ? "" : clear.hidden
        ? "No status changes recorded yet." : "No entries match your filters.";
    const first = (page - 1) * data.page_size + 1;
    document.getElementById("page-info").textContent =
        `${first}–${first + data.entries.length - 1} of ${data.total} entries`;
    previous.disabled = page === 1;
    next.disabled = page * data.page_size >= data.total;
    exportButton.disabled = !data.total;
}

function loadPage(target = 1, delay = 0, focusFirst = false) {
    clearTimeout(timer);
    const id = ++requestId;
    clear.hidden = ![search, actor, statusFilter, fromDate, toDate].some(field => field.value);
    error.textContent = "";
    exportButton.disabled = true;
    if (!fromDate.validity.valid || !toDate.validity.valid ||
        (fromDate.value && toDate.value && fromDate.valueAsNumber > toDate.valueAsNumber)) {
        error.textContent = "Enter a valid date range. From date must be on or before To date.";
        reportList.hidden = true;
        reportCount.textContent = listMessage.textContent = "";
        refreshReports.disabled = false;
        return;
    }
    refreshReports.disabled = reportList.inert = true;
    listMessage.textContent = "Loading audit entries…";
    timer = setTimeout(async () => {
        try {
            const params = parameters();
            params.set("page", target);
            const data = await fetchReports(endpoint + "?" + params);
            if (id !== requestId) return;
            display(data);
            if (focusFirst && data.total) {
                reportList.inert = false;
                reportRows.querySelector("summary").focus({ preventScroll: true });
                reportList.scrollIntoView({ block: "start" });
            }
        } catch {
            if (id !== requestId) return;
            reportList.hidden = true;
            reportCount.textContent = listMessage.textContent = "";
            error.textContent = "Could not load the audit log. Select Refresh to try again.";
        } finally {
            if (id === requestId) refreshReports.disabled = reportList.inert = false;
        }
    }, delay);
}

filters.addEventListener("input", event => loadPage(1, event.target === search ? 250 : 0));
clear.addEventListener("click", () => {
    for (const field of filters.querySelectorAll("input, select")) field.value = "";
    loadPage();
    search.focus();
});
previous.addEventListener("click", () => loadPage(page - 1, 0, true));
next.addEventListener("click", () => loadPage(page + 1, 0, true));
refreshReports.addEventListener("click", () => loadPage(page));
exportButton.addEventListener("click", () => {
    location.href = endpoint + ".csv?" + parameters();
});
window.addEventListener("pageshow", event => {
    if (event.persisted) loadPage(page);
});
loadPage();
