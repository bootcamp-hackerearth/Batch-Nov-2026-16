function renderCapaDetails(details, report, action) {
    renderDetails(details.querySelector(".analysis-details"), report);
    if (!action) return;
    const info = details.querySelector(".action-details");
    function line(label, value) {
        const p = document.createElement("p");
        const strong = document.createElement("strong");
        strong.textContent = label;
        p.append(strong, " ", value);
        info.append(p);
    }
    line("CAPA ID", action.capa_id);
    line("Defect", report.description + " · " + formatLabel(report.severity));
    line("NCR status", report.ncr_status === "capa_open" ? "CAPA open" : formatLabel(report.ncr_status));
    line("RCA status", formatLabel(report.rca_status));
    if (action.implemented_at) {
        line("Implemented on", reportTimestamp.format(new Date(action.implemented_at)));
        const implementation = action.effectiveness_result ? action.implementation_evidence_ref : action.evidence_ref;
        line("Implementation evidence", implementation || "Unavailable");
        const due = capaDate.format(new Date(action.effectiveness_check_due));
        if (action.effectiveness_result) {
            line("Effectiveness check due", due);
            line("Verification evidence", action.evidence_ref);
            line("Effectiveness", formatLabel(action.effectiveness_result) + " · " + action.verified_by
                + " · " + reportTimestamp.format(new Date(action.verified_at)));
        } else {
            const hint = action.can_check_effectiveness ? " · Due for owner verification"
                : report.ncr_status === "investigating" ? " · Waiting for RCA approval and reimplementation"
                : report.ncr_status !== "verifying" ? " · Waiting for all actions to be implemented" : "";
            line("Effectiveness check", due + hint);
        }
    }
    const related = details.querySelector(".related");
    const completed = report.capas.filter(item => item.days_left === null).length;
    const progress = document.createElement("strong");
    progress.textContent = `${completed} of ${report.capas.length} actions implemented`;
    related.append(progress);
    for (const other of report.capas) {
        if (other === action) continue;
        const sibling = document.createElement("div");
        sibling.textContent = `${other.action} · ${other.owner} · ${formatLabel(other.status)}`;
        related.append(sibling);
    }
}
