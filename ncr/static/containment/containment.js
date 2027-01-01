function updateDeadline(time) {
    const minutes = Math.ceil((Date.parse(time.dateTime) - Date.now()) / 60000);
    const hours = Math.floor(minutes / 60);
    time.dataset.status = minutes <= 0 ? "overdue" : "pending";
    time.textContent = minutes <= 0 ? "Overdue"
        : hours ? `${hours}h ${minutes % 60}m` : `${minutes}m`;
}

function pendingRow(report) {
    const row = newReportRow(report);
    const time = row.querySelector(".deadline");
    time.dateTime = report.due_at;
    time.title = reportTimestamp.format(new Date(report.due_at));
    updateDeadline(time);
    row.querySelector(".deadline-at").textContent = time.title;
    row.querySelector(".report-author").textContent = report.detected_by;
    row.querySelector(".hold-status").textContent = report.lot_hold ? "Yes" : "No";
    const severity = row.querySelector(".report-severity");
    severity.textContent = formatLabel(report.severity);
    severity.dataset.severity = report.severity;

    const button = row.querySelector(".contain-button");
    button.setAttribute("aria-label", `Contain ${report.item_id}, NCR ${report.ncr_id}`);
    button.addEventListener("click", () => openContainment(report, () => {
        button.closest(".report-row").remove();
        reportCount.textContent = reportRows.childElementCount;
        reportList.hidden = !reportRows.childElementCount;
        loadReports();
    }));
    return row;
}

const loadReports = createReportList("/api/v1/reports/containment?view=pending",
    "No NCRs are waiting for containment.", pendingRow);
loadReports().then(() => {
    const action = requestedAction();
    if (action?.start === "contain") action.target.querySelector(".contain-button").click();
});
setInterval(() => reportRows.querySelectorAll(".deadline").forEach(updateDeadline), 30000);
