const reportList = document.getElementById("report-list");
const reportRows = document.getElementById("report-rows");
const reportTemplate = document.getElementById("report-template");
const reportCount = document.getElementById("report-count");
const listMessage = document.getElementById("list-message");
const refreshReports = document.getElementById("refresh");
const reportDate = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium" });
const reportTimestamp = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short" });

function selectReportTab() {
    const requestedView = new URLSearchParams(location.search).get("view");
    const tabs = [...document.querySelectorAll(".ncr-tabs a")];
    const tab = tabs.find(link => link.dataset.view === requestedView) || tabs[0];
    const view = tab.dataset.view;
    tab.setAttribute("aria-current", "page");
    document.body.dataset.view = view;
    document.getElementById("view-title").textContent = tab.textContent;
    document.title = tab.textContent + " | NCR & CAPA";
    return view;
}

function formatLabel(value) {
    return value[0].toUpperCase() + value.slice(1).replaceAll("_", " ");
}

function newReportRow(report, id = "ncr-" + report.ncr_id) {
    const row = reportTemplate.content.cloneNode(true);
    row.querySelector(".report-row").id = id;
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

// Dashboard links open an eligible dialog once. Never submit a workflow from a link.
function requestedAction() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target || !reportRows.contains(target)) return null;
    target.scrollIntoView({ block: "nearest" });
    const url = new URL(location.href);
    const start = url.searchParams.get("start");
    url.searchParams.delete("start");
    history.replaceState(null, "", url);
    return { target, start };
}
