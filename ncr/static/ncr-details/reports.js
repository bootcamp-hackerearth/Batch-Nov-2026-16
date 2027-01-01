const isRepeat = document.body.dataset.view === "repeats";
const searchBox = `<label class="search">${icon("search")}<input type="search" id="search" maxlength="100" placeholder="Search item, NCR ID or defect" aria-label="Search item, NCR ID or defect"></label>`;
const filters = {
    all: "All statuses",
    active: "Active NCRs",
    ready: "Ready to close",
    late: "Overdue actions",
    attention: "Needs attention",
    ...statuses,
};
let timer;
function match(r, q) {
    return [
        r.item_id,
        r.ncr_id,
        shortId(r),
        r.description,
        r.root_cause_category,
        r.serial_no,
        r.lot_id,
        ...r.capas.map((a) => a.action),
    ]
        .join(" ")
        .toLowerCase()
        .includes(q);
}
function renderPage() {
    const selected = $("#filter")?.value || new URLSearchParams(location.search).get("filter");
    const query = $("#search")?.value || "";
    const groups = [...new Set(repeatGroups.map((g) => g[0].root_cause_category))].sort();
    const choices = isRepeat
        ? [["all", "All causes"], ...groups.map((g) => [g, label(g)])]
        : Object.entries(filters);
    page.innerHTML =
        `<nav class="tabs" aria-label="NCR sections">
 <a href="${reportsUrl}" ${!isRepeat ? 'aria-current="page"' : ""}>NCR Reports</a>
 <a href="/static/create-ncr/index.html">Raise an NCR</a>
 <a href="/static/repeats/index.html" ${isRepeat ? 'aria-current="page"' : ""}>Repeats</a></nav>` +
        (isRepeat
            ? heading("Repeat NCRs", "Same item and root cause category within the last 180 days.")
            : heading("NCR Reports", "Select an item to view the full report.")) +
        `<section class="panel"><div class="tools">${searchBox}<select id="filter" aria-label="${isRepeat ? "Root cause category" : "Report status"}">${options(choices)}</select><span class="dim" id="count" role="status"></span></div><div id="results"></div></section>`;
    if (choices.some(([k]) => k === selected)) $("#filter").value = selected;
    $("#search").value = query;
    $("#search").oninput = () => {
        clearTimeout(timer);
        timer = setTimeout(renderResults, 300);
    };
    $("#filter").onchange = renderResults;
    renderResults();
}
function renderResults() {
    const term = $("#search").value.toLowerCase().trim(),
        f = $("#filter").value;
    if (isRepeat) {
        const groups = repeatGroups.filter(
            (group) =>
                (f === "all" || group[0].root_cause_category === f) && group.some((r) => match(r, term)),
        );
        $("#count").textContent =
            `${groups.flat().length} NCRs in ${groups.length} ${groups.length === 1 ? "group" : "groups"}`;
        $("#results").innerHTML =
            groups
                .map(
                    (group, i) =>
                        `<details class="group" ${!i || term ? "open" : ""}><summary><strong>${esc(group[0].item_id)}</strong>${pill(label(group[0].root_cause_category), "violet")}<small>${esc(group[0].item_name)} · ${group.length} occurrences</small>${icon("arrow")}</summary>${table(group)}</details>`,
                )
                .join("") ||
            empty("No matching repeat groups", "Only groups with at least two NCRs appear here.");
    } else {
        const rows = reports.filter(
            (r) =>
                match(r, term) &&
                (f === "all" ||
                    r.status === f ||
                    (f === "active" && active(r)) ||
                    (f === "ready" && r.can_close) ||
                    (f === "late" && overdue(r)) ||
                    (f === "attention" && needsAction(r))),
        );
        $("#count").textContent = rows.length + (rows.length === 1 ? " report" : " reports");
        $("#results").innerHTML = reports.length
            ? table(rows)
            : empty("No reports yet", "Select Raise an NCR to begin.");
    }
}
loadRegister();
