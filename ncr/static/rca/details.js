const methodLabels = { "5why": "5 Whys", fishbone: "Fishbone" };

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
