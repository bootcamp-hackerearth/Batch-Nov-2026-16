function renderPage() {
    const raiseLink = `<a href="/static/create-ncr/index.html" class="btn solid">${icon("plus")}Raise an NCR</a>`;
    const overdue = reports.reduce((n, r) => n + lateActions(r).length + Number(r.late_hold), 0);
    const cards = [
        ["Active NCRs", reports.filter(active).length, "file", "", "active", "All stages before closure"],
        ["Overdue actions", overdue, "clock", "red", "late", "Containment and CAPAs"],
        [
            "Ready to close",
            reports.filter((r) => r.can_close).length,
            "check",
            "green",
            "ready",
            "All checks passed",
        ],
        ["Repeat NCRs", repeatGroups.flat().length, "repeat", "violet", "repeats", "Over the last 180 days"],
    ];
    const tasks = reports
        .filter(needsAction)
        .sort((a, b) => priority(a) - priority(b) || a.detected_at.localeCompare(b.detected_at));
    function priority(r) {
        if (r.status === "open" && r.severity === "critical") return 0;
        if (r.late_hold) return 1;
        return lateActions(r).length ? 2 : 3;
    }
    function task(r) {
        const k = priority(r),
            txt = ["Critical NCR", "Containment overdue", "CAPA overdue", "Verification due"][k];
        const a = lateActions(r)[0] || r.capas.find((a) => a.can_verify);
        return `<div class="entry task"><div class="line">${badge(["alert", "hold", "clock", "target"][k], ["red", "amber", "amber", ""][k])}<div><h3>${txt} · ${esc(r.item_id)}</h3><p>${shortId(r)} · ${esc(a?.action || r.description)}</p></div></div>${actionButton(r)}</div>`;
    }
    const stages = [
        ["open", "Containment", "amber"],
        ["contained", "Awaiting RCA", "blue"],
        ["investigating", "Investigation & approval", "violet"],
        ["capa_open", "CAPA implementation", "blue"],
        ["verifying", "Verification & closure", "green"],
    ];
    page.innerHTML =
        heading(
            "Overview",
            new Date().toLocaleDateString("en-GB", {
                weekday: "long",
                day: "numeric",
                month: "long",
                year: "numeric",
            }),
            raiseLink,
        ) +
        `<div class="cards">${cards.map(([title, num, i, c, url, hint]) => `<a href="${url === "repeats" ? "/static/repeats/index.html" : reportsUrl + "?filter=" + url}" class="card"><span class="label">${title}</span><strong>${num}</strong>${badge(i, c)}<small>${hint}</small></a>`).join("")}</div>
 <div class="lower"><section class="panel"><div class="split"><div class="flex"><h2>Needs attention</h2>${pill(tasks.length, "amber")}</div><a class="link" href="${reportsUrl}?filter=attention">View all ${icon("arrow")}</a></div>${tasks.slice(0, 3).map(task).join("") || empty("You’re up to date", "No urgent actions right now.")}</section>
 <section class="panel"><div class="split"><h2>Active NCRs by stage</h2></div>${stages.map(([s, name, c]) => `<a class="stage" href="${reportsUrl}?filter=${s}"><i class="dot ${c}"></i>${name}<strong>${reports.filter((r) => r.status === s).length}</strong>${icon("arrow")}</a>`).join("")}</section></div>
 <section class="panel"><div class="split"><h2>Recent reports</h2><a href="${reportsUrl}" class="link">All reports ${icon("arrow")}</a></div>${reports.length ? table(reports.slice(0, 4)) : empty("No reports yet", "Raise an NCR to begin.")}</section>`;
}

loadRegister();
