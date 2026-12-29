function reportRow(report) {
    const row = newReportRow(report);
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
    button.addEventListener("click", () => openContainment(report, updateContainmentRow));
    return row;
}

function updateContainmentRow(report, saved) {
    const row = document.getElementById("ncr-" + report.ncr_id);
    if (saved) {
        row.replaceWith(reportRow({ ...report, status: "contained" }));
    } else {
        row.querySelector(".contain-button").disabled = true;
    }
    loadReports();
}

const loadReports = createReportList("/api/v1/ncrs", "No NCRs have been raised yet.", reportRow);
loadReports().then(() => {
    const target = document.getElementById(location.hash.slice(1));
    if (target && reportRows.contains(target)) {
        target.querySelector("details").open = true;
        target.scrollIntoView({ block: "nearest" });
    }
});
