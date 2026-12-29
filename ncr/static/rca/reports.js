const requestedView = new URLSearchParams(location.search).get("view");
const tabs = [...document.querySelectorAll(".ncr-tabs a")];
const tab = tabs.find(link => link.dataset.view === requestedView) || tabs[0];
const view = tab.dataset.view;
const queue = view === "pending";
tab.setAttribute("aria-current", "page");
document.body.dataset.view = view;
document.getElementById("view-title").textContent = tab.textContent;
document.title = tab.textContent + " | NCR & CAPA";

const search = document.getElementById("search");
const methodFilter = document.getElementById("method-filter");
const categoryFilter = document.getElementById("category-filter");
const statusFilter = document.getElementById("status-filter");
methodFilter.hidden = categoryFilter.hidden = queue;
statusFilter.hidden = view !== "all";
const notice = document.getElementById("report-notice");
const methodLabels = { "5why": "5 Whys", fishbone: "Fishbone" };
const emptyMessages = {
    all: "No root cause analyses have been recorded yet.",
    pending: "No contained NCRs are waiting for analysis.",
    approval: "No analyses are waiting for approval."
};
let reports = [];
let approvers = [];

function renderDetails(container, report) {
    container.replaceChildren();
    function line(label, text) {
        const p = document.createElement("p");
        const title = document.createElement("strong");
        title.textContent = label;
        p.append(title, " ", text);
        container.append(p);
    }
    line("Containment", report.action || "Unavailable");
    if (report.done_at) line("Contained on", reportTimestamp.format(new Date(report.done_at)) + " · Owner " + report.owner);
    if (!report.rca_status) return;
    line("Analysis", methodLabels[report.method] + " · " + formatLabel(report.root_cause_category));
    line("Problem statement", report.problem_statement);
    const whys = report.method === "5why";
    const chain = document.createElement(whys ? "ol" : "ul");
    chain.className = "cause-chain";
    for (const [i, cause] of report.cause_chain.entries()) {
        const item = document.createElement("li");
        if (whys) {
            const label = document.createElement("strong");
            label.textContent = "Why " + (i + 1);
            item.append(label);
        }
        item.append(cause);
        chain.append(item);
    }
    container.append(chain);
    line("Created by", report.created_by + " · " + reportTimestamp.format(new Date(report.created_at)));
    if (report.approved_at) {
        line("Approved by", report.approved_by + " · " + reportTimestamp.format(new Date(report.approved_at)));
    }
}

function rcaRow(report) {
    const row = newReportRow(report);
    row.querySelector(".reporter").textContent = report.detected_by;
    row.querySelector(".repeat-flag").hidden = !report.repeat_flag;
    row.querySelector(".report-owner").textContent = queue ? report.owner : report.created_by;
    const time = row.querySelector("time");
    time.dateTime = queue ? report.done_at : report.created_at;
    time.textContent = reportDate.format(new Date(time.dateTime));
    const button = row.querySelector("button");
    if (queue) {
        const severity = row.querySelector(".report-severity");
        severity.textContent = formatLabel(report.severity);
        severity.dataset.severity = report.severity;
        button.textContent = "Add RCA";
    } else {
        row.querySelector(".report-method").textContent = methodLabels[report.method];
        row.querySelector(".report-category").textContent = formatLabel(report.root_cause_category);
        const status = row.querySelector(".report-status");
        status.textContent = formatLabel(report.rca_status);
        status.dataset.status = report.rca_status;
        button.textContent = {
            pending: "Review & Approve", approved: "View RCA", needs_revision: "Revise RCA"
        }[report.rca_status];
    }
    button.setAttribute("aria-label", `${button.textContent} for ${report.item_id}, NCR ${report.ncr_id}`);
    button.addEventListener("click", () => {
        if (queue || report.rca_status === "needs_revision") openRca(report);
        else openReview(report);
    });
    const details = row.querySelector("details");
    details.addEventListener("toggle", () => {
        if (details.open) renderDetails(details.querySelector(".analysis-details"), report);
    });
    return row;
}

function renderReports() {
    const term = search.value.trim().toLowerCase();
    const matches = reports.filter(report =>
        (!methodFilter.value || methodFilter.value === report.method) &&
        (!categoryFilter.value || categoryFilter.value === report.root_cause_category) &&
        (!statusFilter.value || statusFilter.value === report.rca_status) &&
        (!term || [report.item_id, report.ncr_id, report.description].some(text => text.toLowerCase().includes(term)))
    );
    reportRows.replaceChildren(...matches.map(rcaRow));
    reportCount.textContent = matches.length;
    reportList.hidden = !matches.length;
    listMessage.textContent = !reports.length ? emptyMessages[view]
        : matches.length ? "" : "No records match your search or filters.";
}

async function loadReports() {
    refreshReports.disabled = true;
    refreshReports.textContent = "Refreshing…";
    reportRows.inert = true;
    const filters = document.querySelector(".rca-filters");
    filters.inert = true;
    try {
        const data = await fetchReports("/api/v1/reports/rca");
        approvers = data.approvers;
        reports = data.reports.filter(report => {
            if (queue) return report.rca_status === null;
            if (view === "approval") return report.rca_status === "pending";
            return report.rca_status !== null;
        });
        renderReports();
        filters.inert = false;
    } catch {
        reportCount.textContent = "";
        reportList.hidden = true;
        listMessage.textContent = "Could not load the RCA report. Select Refresh to try again.";
    } finally {
        reportRows.inert = false;
        refreshReports.disabled = false;
        refreshReports.textContent = "Refresh";
    }
}

function finishAction(report, saved, action) {
    notice.dataset.warning = !saved;
    notice.textContent = saved ? `RCA ${action} for ${report.item_id}.` :
        "This NCR has changed or is no longer available. Check the updated list.";
    notice.scrollIntoView({ block: "nearest" });
    loadReports();
}

const openRca = createRcaDialog(document.getElementById("rca-dialog"), (report, saved) => {
    finishAction(report, saved, queue ? "submitted for approval" : "resubmitted for approval");
});
for (const option of document.querySelectorAll("#rca-category option")) {
    if (option.value) categoryFilter.add(option.cloneNode(true));
}

const review = document.getElementById("review-dialog");
const reviewFields = review.querySelector("fieldset");
const approver = document.getElementById("approver");
const approve = review.querySelector('[type="submit"]');
const reviewError = review.querySelector(".form-error");
let selectedReport;

function openReview(report) {
    selectedReport = report;
    const pending = report.rca_status === "pending";
    reviewError.textContent = "";
    document.getElementById("review-title").textContent = pending ? "Review & Approve" : "Approved RCA";
    document.getElementById("review-item").textContent = report.item_id;
    document.getElementById("review-defect").textContent = report.description;
    document.getElementById("review-id").textContent = report.ncr_id;
    renderDetails(review.querySelector(".analysis-details"), report);
    review.querySelector(".btn-outline-secondary").textContent = pending ? "Cancel" : "Close";
    document.getElementById("approval-fields").hidden = approve.hidden = !pending;
    const eligible = approvers.filter(user => user.user_id.toLowerCase() !== report.detected_by.trim().toLowerCase());
    approver.replaceChildren(new Option("Select quality engineer", ""));
    for (const user of eligible) approver.add(new Option(`${user.user_id} · ${user.name}`, user.user_id));
    approve.disabled = approver.disabled = !pending || !eligible.length;
    document.getElementById("approver-note").textContent = eligible.length
        ? `The NCR reporter (${report.detected_by}) cannot approve this analysis.`
        : "No eligible quality engineers are available.";
    review.showModal();
    review.scrollTop = 0;
}

for (const button of review.querySelectorAll('[type="button"]')) {
    button.addEventListener("click", () => review.close());
}
review.addEventListener("cancel", event => {
    if (reviewFields.disabled) event.preventDefault();
});
review.querySelector("form").addEventListener("submit", async event => {
    event.preventDefault();
    if (reviewFields.disabled || approve.disabled) return;
    reviewFields.disabled = true;
    reviewError.textContent = "";
    approve.textContent = "Approving…";
    let saved;
    try {
        const url = `/api/v1/ncrs/${encodeURIComponent(selectedReport.ncr_id)}/rca/approve`;
        const { status, result } = await postNcrData(url, { approver_id: approver.value });
        saved = status === 200;
        if (!saved && status !== 404 && status !== 409) {
            reviewError.textContent = result.error || "Could not approve the RCA.";
            return;
        }
    } catch {
        reviewError.textContent = "Could not confirm approval. Refresh the list before retrying.";
        return;
    } finally {
        reviewFields.disabled = false;
        approve.textContent = "Approve RCA";
    }
    review.close();
    finishAction(selectedReport, saved, "approved");
});

refreshReports.addEventListener("click", () => {
    notice.textContent = "";
    loadReports();
});
document.querySelector(".rca-filters").addEventListener("input", renderReports);
window.addEventListener("pageshow", event => {
    if (event.persisted) {
        notice.textContent = "";
        loadReports();
    }
});
loadReports();
