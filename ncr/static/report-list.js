const reportList = document.getElementById("report-list");
const reportRows = document.getElementById("report-rows");
const reportTemplate = document.getElementById("report-template");
const reportCount = document.getElementById("report-count");
const listMessage = document.getElementById("list-message");
const refreshReports = document.getElementById("refresh");
const reportDate = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium" });
const reportTimestamp = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short" });

// Keep the current section visible when the sidebar becomes a horizontal menu.
const menu = document.querySelector(".sidebar .nav");
const currentLink = menu.querySelector("[aria-current]");
new ResizeObserver(() => {
    if (menu.scrollWidth > menu.clientWidth) {
        menu.scrollLeft = currentLink.offsetLeft - menu.offsetLeft
            - (menu.clientWidth - currentLink.offsetWidth) / 2;
    }
}).observe(menu);

function formatLabel(value) {
    return value[0].toUpperCase() + value.slice(1).replaceAll("_", " ");
}

function newReportRow(report) {
    const row = reportTemplate.content.cloneNode(true);
    row.querySelector(".report-row").id = "ncr-" + report.ncr_id;
    row.querySelector(".report-item").textContent = report.item_id;
    row.querySelector(".report-source").textContent = report.source === "final"
        ? "Final inspection" : formatLabel(report.source);
    row.querySelector(".report-defect").textContent = report.description;
    row.querySelector(".report-id").textContent = report.ncr_id;
    return row;
}

async function fetchReports(url) {
    const response = await fetch(url, {
        cache: "no-store",
        signal: AbortSignal.timeout(10000)
    });
    if (!response.ok) throw new Error("Reports unavailable");
    return response.json();
}

function createReportList(reportUrl, emptyMessage, renderRow, fetchList = fetchReports) {
    async function loadReports() {
        reportRows.inert = true;
        refreshReports.disabled = true;
        refreshReports.textContent = "Refreshing…";
        try {
            const reports = await fetchList(reportUrl);
            reportRows.replaceChildren(...reports.map(renderRow));
            reportCount.textContent = reports.length;
            reportList.hidden = !reports.length;
            listMessage.textContent = reports.length ? "" : emptyMessage;
        } catch {
            listMessage.textContent = "Could not load current reports. Select Refresh to try again.";
        } finally {
            reportRows.inert = false;
            refreshReports.disabled = false;
            refreshReports.textContent = "Refresh";
        }
    }

    refreshReports.addEventListener("click", () => {
        const notice = document.getElementById("report-notice");
        if (notice) notice.textContent = "";
        loadReports();
    });
    return loadReports;
}
