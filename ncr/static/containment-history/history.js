async function fetchHistory(url) {
    const reports = await fetchReports(url);
    // Older servers omit eligibility. Saving the first RCA moves the NCR out of "contained".
    const missing = reports.filter(report => report.can_add_rca == null);
    if (missing.length) {
        const ncrs = await fetchReports("/api/v1/ncrs");
        const statuses = new Map(ncrs.map(ncr => [ncr.ncr_id, ncr.status]));
        for (const report of missing) {
            const status = statuses.get(report.ncr_id);
            if (status) report.can_add_rca = status === "contained";
        }
    }
    return reports;
}

function historyRow(report) {
    const row = newReportRow(report);
    const completed = new Date(report.done_at);
    const time = row.querySelector("time");
    time.dateTime = report.done_at;
    time.textContent = reportDate.format(completed);
    const compliance = row.querySelector(".report-status");
    compliance.textContent = report.late ? "Late" : "On time";
    compliance.dataset.status = report.late ? "late" : "on-time";
    row.querySelector(".report-owner").textContent = report.owner;
    row.querySelector(".recorded-by").textContent = report.recorded_by || "Unavailable";
    row.querySelector(".hold-status").textContent = report.lot_hold ? "Yes" : "No";
    row.querySelector(".deadline-at").textContent = reportTimestamp.format(new Date(report.due_at));
    row.querySelector(".completed-at").textContent = reportTimestamp.format(completed);
    row.querySelector(".recorded-action strong").textContent = report.action;

    const button = row.querySelector(".contain-button");
    button.disabled = report.can_add_rca !== true;
    if (button.disabled) button.textContent = report.can_add_rca === false ? "RCA Created" : "Unavailable";
    button.setAttribute("aria-label", `${button.textContent} for ${report.item_id}, NCR ${report.ncr_id}`);
    button.addEventListener("click", () => openRca(report));
    return row;
}

const openRca = createRcaDialog(document.getElementById("rca-dialog"), (report, saved) => {
    const notice = document.getElementById("report-notice");
    notice.dataset.warning = !saved;
    notice.textContent = saved
        ? `RCA created for ${report.item_id}. It is pending approval.`
        : "This NCR is no longer available for a new RCA. Check the updated list.";
    notice.scrollIntoView({ block: "nearest" });
    const row = document.getElementById("ncr-" + report.ncr_id);
    row.replaceWith(historyRow({ ...report, can_add_rca: false }));
    loadReports();
});

const loadReports = createReportList("/api/v1/reports/containment?view=history",
    "No containments have been completed yet.", historyRow, fetchHistory);
loadReports();
