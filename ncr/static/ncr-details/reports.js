const reportList = document.getElementById("report-list");
const reportRows = document.getElementById("report-rows");
const reportTemplate = document.getElementById("report-template");
const reportCount = document.getElementById("report-count");
const listMessage = document.getElementById("list-message");
const refreshReports = document.getElementById("refresh");
const reportDate = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium" });
const notice = document.getElementById("report-notice");
const dialog = document.getElementById("containment-dialog");
const form = document.getElementById("containment-form");
const fields = form.querySelector("fieldset");
const saveButton = form.querySelector('[type="submit"]');
const formError = document.getElementById("containment-error");
let selectedReport;

function formatLabel(value) {
    return value[0].toUpperCase() + value.slice(1).replaceAll("_", " ");
}

function reportRow(report) {
    const row = reportTemplate.content.cloneNode(true);
    row.querySelector(".report-row").id = "ncr-" + report.ncr_id;
    row.querySelector(".report-item").textContent = report.item_id;
    row.querySelector(".report-source").textContent = report.source === "final"
        ? "Final inspection" : formatLabel(report.source);
    row.querySelector(".report-defect").textContent = report.description;
    row.querySelector(".report-id").textContent = report.ncr_id;
    row.querySelector(".report-author").textContent = report.detected_by;

    const severity = row.querySelector(".report-severity");
    severity.textContent = formatLabel(report.severity);
    severity.dataset.severity = report.severity;
    const status = row.querySelector(".report-status");
    status.textContent = report.status === "capa_open" ? "CAPA open" : formatLabel(report.status);
    status.dataset.status = report.status;

    const date = row.querySelector("time");
    date.dateTime = report.detected_at;
    date.textContent = reportDate.format(new Date(report.detected_at));

    const button = row.querySelector(".contain-button");
    button.disabled = report.status !== "open";
    if (button.disabled) button.textContent = "Contained";
    button.setAttribute("aria-label", `${button.textContent} for ${report.item_id}, NCR ${report.ncr_id}`);
    button.addEventListener("click", () => openContainment(report));
    return row;
}

function openContainment(report) {
    selectedReport = report;
    form.reset();
    formError.textContent = "";
    document.getElementById("containment-item").textContent = report.item_id;
    document.getElementById("containment-id").textContent = report.ncr_id;
    document.getElementById("containment-defect").textContent = report.description;
    const severity = document.getElementById("containment-severity");
    severity.textContent = formatLabel(report.severity);
    severity.dataset.severity = report.severity;

    const critical = report.severity === "critical";
    form.elements.lot_hold.checked = critical;
    form.elements.lot_hold.disabled = critical;
    document.getElementById("hold-label").textContent = critical
        ? "Lot already on hold for this critical NCR" : "Place lot on hold";
    dialog.showModal();
}

for (const button of form.querySelectorAll('[type="button"]')) {
    button.addEventListener("click", () => dialog.close());
}
dialog.addEventListener("cancel", event => {
    if (fields.disabled) event.preventDefault();
});

form.addEventListener("submit", async event => {
    event.preventDefault();
    if (fields.disabled) return;
    const data = Object.fromEntries(new FormData(form));
    data.action = data.action.trim();
    data.lot_hold = form.elements.lot_hold.checked;
    if (!data.action) {
        formError.textContent = "Describe the containment action.";
        form.elements.action.focus();
        return;
    }

    const report = selectedReport;
    formError.textContent = "";
    fields.disabled = true;
    saveButton.textContent = "Saving…";
    try {
        const url = `/api/v1/ncrs/${encodeURIComponent(report.ncr_id)}/containment`;
        const { status, result } = await postNcrData(url, data);
        // The API commits late containment before returning 422.
        const late = status === 422 && result.late === true;
        const saved = (status === 200 || late) && result.status === "contained";
        if (!saved && status !== 409 && status !== 404) {
            formError.textContent = result.error || "Could not record containment.";
            return;
        }

        dialog.close();
        const row = document.getElementById("ncr-" + report.ncr_id);
        // Keep the action disabled even if the following refresh fails.
        if (saved) {
            row.replaceWith(reportRow({ ...report, status: "contained" }));
        } else {
            row.querySelector(".contain-button").disabled = true;
        }
        notice.dataset.warning = late || !saved;
        notice.textContent = saved
            ? `Containment recorded for ${report.item_id}${late ? " after the deadline" : ""}.`
            : "This NCR is no longer open or available. Check the updated list.";
        notice.scrollIntoView({ block: "nearest" });
        loadReports();
    } catch {
        formError.textContent = "Could not confirm the save. Refresh NCR Reports before retrying.";
    } finally {
        fields.disabled = false;
        saveButton.textContent = "Record containment";
    }
});

async function loadReports() {
    reportRows.inert = true;
    refreshReports.disabled = true;
    refreshReports.textContent = "Refreshing…";
    try {
        const response = await fetch("/api/v1/ncrs", {
            cache: "no-store",
            signal: AbortSignal.timeout(10000)
        });
        if (!response.ok) throw new Error("Reports unavailable");
        const reports = await response.json();
        reportRows.replaceChildren(...reports.map(reportRow));
        reportCount.textContent = reports.length;
        reportList.hidden = !reports.length;
        listMessage.textContent = reports.length ? "" : "No NCRs have been raised yet.";
    } catch {
        listMessage.textContent = "Could not load current reports. Select Refresh to try again.";
    } finally {
        reportRows.inert = false;
        refreshReports.disabled = false;
        refreshReports.textContent = "Refresh";
    }
}

refreshReports.addEventListener("click", () => {
    notice.textContent = "";
    loadReports();
});
loadReports().then(() => {
    const target = document.getElementById(location.hash.slice(1));
    if (target && reportRows.contains(target)) {
        target.querySelector("details").open = true;
        target.scrollIntoView({ block: "nearest" });
    }
});
