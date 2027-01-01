const view = selectReportTab();
const filters = document.querySelector(".capa-filters");
const search = document.getElementById("search");
const typeFilter = document.getElementById("type-filter");
const ownerFilter = document.getElementById("owner-filter");
const statusFilter = document.getElementById("status-filter");
const notice = document.getElementById("report-notice");
const emptyMessages = {
    all: "No checks yet. Implement a CAPA to schedule its effectiveness check.",
    verification: "No CAPAs are ready for verification.",
    upcoming: "No upcoming effectiveness checks."
};
const labels = Object.fromEntries([...statusFilter.options].map(option => [option.value, option.text]));
let records = [];
let users = [];

if (view === "verification") {
    for (const option of [...statusFilter.options]) {
        if (option.value && !["today", "overdue"].includes(option.value)) option.remove();
    }
} else if (view === "upcoming") {
    statusFilter.hidden = true;
    document.getElementById("check-guide").textContent =
        "Checks become available on the due date (UTC), once all actions on the NCR are implemented.";
}

function rcaUrl(report) {
    return "../rca/index.html#ncr-" + report.ncr_id;
}

const verify = createVerificationDialog(document.getElementById("verification-dialog"), (report, effective) => {
    notice.dataset.warning = !effective;
    if (effective) {
        notice.textContent = `CAPA verified effective for ${report.item_id}.`;
    } else {
        const link = document.createElement("a");
        link.href = rcaUrl(report);
        link.textContent = "Revise RCA";
        notice.replaceChildren(`CAPA not effective for ${report.item_id}. The NCR is back in investigation. `, link);
    }
    notice.scrollIntoView({ block: "nearest" });
    loadReports();
});

function checkStatus(action) {
    if (action.effectiveness_result) return action.effectiveness_result;
    if (action.can_check_effectiveness) return action.check_days_left < 0 ? "overdue" : "today";
    return action.check_days_left > 0 ? "upcoming" : "waiting";
}

function compareChecks(a, b) {
    // Actionable checks first, then blocked and upcoming checks, then the latest results.
    const left = a.action, right = b.action;
    if (left.verified_at && right.verified_at) return right.verified_at.localeCompare(left.verified_at);
    if (left.verified_at || right.verified_at) return left.verified_at ? 1 : -1;
    return Number(right.can_check_effectiveness) - Number(left.can_check_effectiveness)
        || left.check_days_left - right.check_days_left;
}

function checkRow({ report, action, status }) {
    const row = newReportRow(report, "capa-" + action.capa_id);
    const details = row.querySelector("details");
    const button = row.querySelector("button");
    const time = row.querySelector("time");
    const badge = row.querySelector(".report-status");
    row.querySelector(".report-defect").textContent = action.action;
    if (view === "upcoming") {
        row.querySelector(".report-source").textContent =
            "Implemented " + capaDate.format(new Date(action.implemented_at)) + " UTC";
    }
    row.querySelector(".report-type").textContent = formatLabel(action.type);
    row.querySelector(".report-owner").textContent = action.owner;
    time.dateTime = action.effectiveness_check_due;
    time.textContent = capaDate.format(new Date(time.dateTime));
    badge.dataset.status = status;
    badge.textContent = labels[status];
    const days = action.check_days_left;
    if (days) {
        const remaining = row.querySelector("small");
        remaining.dataset.due = days < 0 ? "overdue" : "upcoming";
        remaining.textContent = `${Math.abs(days)} day${Math.abs(days) === 1 ? "" : "s"} ${days < 0 ? "late" : "left"}`;
    }
    details.addEventListener("toggle", () => {
        if (details.open && !details.querySelector(".action-details").hasChildNodes()) {
            renderCapaDetails(details, report, action);
        }
    });
    function label(text) {
        button.textContent = text;
        button.setAttribute("aria-label", `${text} for ${report.item_id}, ${action.action}`);
    }
    if (action.can_check_effectiveness) {
        label("Verify");
        button.setAttribute("aria-haspopup", "dialog");
        button.addEventListener("click", () => verify(report, action, users));
    } else if (status === "not_effective" && report.rca_status === "needs_revision") {
        label("Revise RCA");
        button.addEventListener("click", () => { location.href = rcaUrl(report); });
    } else {
        label("View details");
        button.classList.add("view-capa");
        button.setAttribute("aria-expanded", "false");
        details.addEventListener("toggle", () => {
            label(details.open ? "Hide details" : "View details");
            button.setAttribute("aria-expanded", String(details.open));
        });
        button.addEventListener("click", () => {
            details.open = !details.open;
            details.querySelector("summary").focus();
        });
    }
    return row;
}

function renderReports() {
    const term = search.value.trim().toLowerCase();
    const matches = records.filter(({ report, action, status }) =>
        (!typeFilter.value || typeFilter.value === action.type) &&
        (!ownerFilter.value || ownerFilter.value === action.owner) &&
        (statusFilter.hidden || !statusFilter.value || statusFilter.value === status) &&
        (!term || [report.item_id, report.ncr_id, report.description, action.capa_id, action.action]
            .some(value => value.toLowerCase().includes(term)))
    );
    reportRows.replaceChildren(...matches.map(checkRow));
    reportCount.textContent = matches.length;
    reportList.hidden = !matches.length;
    listMessage.textContent = !records.length ? emptyMessages[view]
        : matches.length ? "" : "No checks match your search or filters.";
}

async function loadReports() {
    refreshReports.disabled = true;
    refreshReports.textContent = "Refreshing…";
    reportRows.inert = filters.inert = true;
    try {
        const data = await fetchReports("/api/v1/reports/capa");
        users = data.users;
        records = [];
        for (const report of data.reports) {
            for (const action of report.capas) {
                if (!action.effectiveness_check_due) continue;
                const status = checkStatus(action);
                if (view === "verification" && !action.can_check_effectiveness) continue;
                if (view === "upcoming" && status !== "upcoming") continue;
                records.push({ report, action, status });
            }
        }
        records.sort(compareChecks);
        const selected = ownerFilter.value;
        const owners = new Set(records.map(({ action }) => action.owner));
        ownerFilter.replaceChildren(new Option("All owners", ""));
        for (const owner of [...owners].sort()) ownerFilter.add(new Option(owner, owner));
        if (owners.has(selected)) ownerFilter.value = selected;
        renderReports();
        filters.inert = false;
    } catch {
        reportList.hidden = true;
        reportCount.textContent = "";
        listMessage.textContent = "Could not load effectiveness checks. Select Refresh to try again.";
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
    if (!link || link.start !== "verify") return;
    const row = records.find(item => item.action && "capa-" + item.action.capa_id === link.target.id);
    if (row?.action.can_check_effectiveness) verify(row.report, row.action, users);
});
