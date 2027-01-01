const view = selectReportTab();
const queue = view === "pending";
const filters = document.querySelector(".capa-filters");
const search = document.getElementById("search");
const typeFilter = document.getElementById("type-filter");
const ownerFilter = document.getElementById("owner-filter");
const statusFilter = document.getElementById("status-filter");
const deadlineFilter = document.getElementById("deadline-filter");
const notice = document.getElementById("report-notice");
const emptyMessages = {
    all: "No CAPAs have been created yet.",
    pending: "No approved NCRs are waiting for their first CAPA.",
    implementation: "No CAPAs are waiting for implementation."
};
let records = [];
let users = [];

if (queue) {
    document.getElementById("item-label").textContent = "Item and defect";
    document.getElementById("owner-label").textContent = "Approved by";
    document.getElementById("date-label").textContent = "Approved on";
    search.placeholder = "Search item, NCR ID or defect";
    for (const select of filters.querySelectorAll("select")) select.hidden = true;
} else if (view === "implementation") {
    statusFilter.hidden = true;
    if (new URLSearchParams(location.search).get("deadline") === "overdue") deadlineFilter.value = "overdue";
}

function finishAction(message) {
    notice.textContent = message;
    notice.scrollIntoView({ block: "nearest" });
    loadReports();
}

const openCapa = createCapaDialog(document.getElementById("capa-dialog"), finishAction);
const openImplementation = createImplementationDialog(document.getElementById("implementation-dialog"), finishAction);

function deadline(days) {
    if (days === null) return "";
    return days < 0 ? "overdue" : days === 0 ? "today" : "upcoming";
}

function showDetails(details, report, action) {
    renderCapaDetails(details, report, action);
    if (action && report.can_add_capa) {
        const related = details.querySelector(".related");
        const add = document.createElement("button");
        add.type = "button";
        add.className = "contain-button";
        add.textContent = "Add another CAPA";
        add.setAttribute("aria-haspopup", "dialog");
        add.addEventListener("click", () => openCapa(report, users));
        related.append(add);
    }
}

function capaRow({ report, action }) {
    const row = newReportRow(report, action ? "capa-" + action.capa_id : undefined);
    const details = row.querySelector("details");
    const button = row.querySelector("button");
    const time = row.querySelector("time");
    row.querySelector(".report-owner").textContent = queue ? report.approved_by : action.owner;
    time.dateTime = queue ? report.approved_at : action.due_date;
    time.textContent = (queue ? reportDate : capaDate).format(new Date(time.dateTime));
    details.addEventListener("toggle", () => {
        if (details.open && !details.querySelector(".analysis-details").hasChildNodes()) {
            showDetails(details, report, action);
        }
    });

    if (queue) {
        const severity = row.querySelector(".report-severity");
        severity.dataset.severity = report.severity;
        severity.textContent = formatLabel(report.severity);
        row.querySelector(".report-category").textContent = formatLabel(report.root_cause_category);
        button.textContent = "Add CAPA";
        button.setAttribute("aria-haspopup", "dialog");
        button.addEventListener("click", () => openCapa(report, users));
    } else {
        row.querySelector(".report-defect").textContent = action.action;
        row.querySelector(".report-type").textContent = formatLabel(action.type);
        const status = row.querySelector(".report-status");
        status.dataset.status = action.status;
        status.textContent = formatLabel(action.status);
        const days = action.days_left;
        const remaining = row.querySelector("small");
        if (days !== null) {
            remaining.dataset.due = deadline(days);
            remaining.textContent = days === 0 ? "Due today" :
                `${Math.abs(days)} day${Math.abs(days) === 1 ? "" : "s"} ${days < 0 ? "late" : "left"}`;
        }
        if (action.can_implement) {
            button.textContent = action.status === "in_progress" ? "Reimplement" : "Implement";
            button.setAttribute("aria-haspopup", "dialog");
            button.addEventListener("click", () => openImplementation(report, action, users));
        } else if (action.status === "in_progress") {
            button.textContent = report.rca_status === "needs_revision" ? "Revise RCA" : "View pending RCA";
            button.addEventListener("click", () => {
                location.href = "../rca/index.html#ncr-" + report.ncr_id;
            });
        } else {
            button.textContent = "View CAPA";
            button.classList.add("view-capa");
            button.setAttribute("aria-expanded", "false");
            details.addEventListener("toggle", () => {
                button.textContent = details.open ? "Hide details" : "View CAPA";
                button.setAttribute("aria-expanded", String(details.open));
                updateButtonLabel();
            });
            button.addEventListener("click", () => {
                details.open = !details.open;
                details.querySelector("summary").focus();
            });
        }
    }
    function updateButtonLabel() {
        button.setAttribute("aria-label", `${button.textContent} for ${report.item_id}, ${action?.action || report.ncr_id}`);
    }
    updateButtonLabel();
    return row;
}

function renderReports() {
    const term = search.value.trim().toLowerCase();
    const matches = records.filter(({ report, action }) => {
        if (term && ![report.item_id, report.ncr_id, report.description, action?.capa_id, action?.action]
            .some(value => value?.toLowerCase().includes(term))) return false;
        return queue || (
            (!typeFilter.value || typeFilter.value === action.type) &&
            (!ownerFilter.value || ownerFilter.value === action.owner) &&
            (!statusFilter.value || statusFilter.value === action.status) &&
            (!deadlineFilter.value || deadlineFilter.value === deadline(action.days_left))
        );
    });
    reportRows.replaceChildren(...matches.map(capaRow));
    reportCount.textContent = matches.length;
    reportList.hidden = !matches.length;
    listMessage.textContent = !records.length ? emptyMessages[view]
        : matches.length ? "" : "No records match your search or filters.";
}

async function loadReports() {
    refreshReports.disabled = true;
    refreshReports.textContent = "Refreshing…";
    reportRows.inert = filters.inert = true;
    try {
        const data = await fetchReports("/api/v1/reports/capa");
        users = data.users;
        if (queue) {
            records = data.reports.filter(report => report.can_add_capa && !report.capas.length)
                .map(report => ({ report }));
        } else {
            records = data.reports.flatMap(report => report.capas.map(action => ({ report, action })));
            if (view === "implementation") {
                records = records.filter(({ action }) => action.days_left !== null)
                    .sort((a, b) => a.action.days_left - b.action.days_left);
            }
            const selected = ownerFilter.value;
            const owners = new Set(records.map(({ action }) => action.owner));
            ownerFilter.replaceChildren(new Option("All owners", ""));
            for (const owner of [...owners].sort()) ownerFilter.add(new Option(owner, owner));
            if (owners.has(selected)) ownerFilter.value = selected;
        }
        renderReports();
        filters.inert = false;
    } catch {
        reportCount.textContent = "";
        reportList.hidden = true;
        listMessage.textContent = "Could not load CAPAs. Select Refresh to try again.";
    } finally {
        reportRows.inert = false;
        refreshReports.disabled = false;
        refreshReports.textContent = "Refresh";
    }
}

function refreshList() {
    notice.textContent = "";
    loadReports();
}
refreshReports.addEventListener("click", refreshList);
filters.addEventListener("input", renderReports);
window.addEventListener("pageshow", event => {
    if (event.persisted) refreshList();
});
loadReports().then(() => {
    const link = requestedAction();
    if (!link || link.start !== "implement") return;
    const row = records.find(item => item.action && "capa-" + item.action.capa_id === link.target.id);
    if (row?.action.can_implement) openImplementation(row.report, row.action, users);
});
