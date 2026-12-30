function createImplementationDialog(dialog, onResult) {
    let report, action;
    const implementedNow = dialog.querySelector("#implemented-now");
    const dateField = dialog.querySelector("#implementation-date");
    function updateImplementationTime() {
        dateField.hidden = implementedNow.checked;
        form.elements.implemented_at.disabled = implementedNow.checked;
    }
    implementedNow.addEventListener("change", updateImplementationTime);

    const form = bindCapaForm(dialog, async data => {
        data.evidence_ref = data.evidence_ref.trim();
        if (!data.evidence_ref) return "Enter an evidence reference.";
        const when = data.implemented_at ? new Date(data.implemented_at) : new Date();
        if (when < new Date(report.approved_at) || when > new Date()) {
            return "Implementation must be between RCA approval and now.";
        }
        const last = report.capas.filter(item => item.can_implement).length === 1;
        const prompt = last
            ? "This is the last outstanding action. Implementation moves this NCR to verification and prevents adding more CAPAs. Continue?"
            : "Mark this action as implemented?";
        if (!window.confirm(prompt)) return;
        data.implemented_at = when.toISOString();
        const url = `/api/v1/capas/${encodeURIComponent(action.capa_id)}/implement`;
        const { status, result } = await postNcrData(url, data);
        if (status !== 200 || !result.effectiveness_check_due) {
            return result.error || "Could not implement this CAPA. Refresh the list and try again.";
        }
        dialog.close();
        const date = capaDate.format(new Date(result.effectiveness_check_due));
        onResult(`CAPA implemented for ${report.item_id}. Effectiveness check due ${date}.`);
    });

    return function openImplementation(selected, capa, users) {
        report = selected;
        action = capa;
        form.reset();
        updateImplementationTime();
        form.querySelector(".form-error").textContent = "";
        form.querySelector("#implementation-title").textContent =
            action.status === "in_progress" ? "Reimplement CAPA" : "Implement CAPA";
        form.querySelector("#implementation-item").textContent = report.item_id + " · " + formatLabel(action.type);
        form.querySelector("#implementation-action").textContent = action.action;
        form.querySelector("#implementation-owner").textContent =
            `Owner ${action.owner} · Due ${capaDate.format(new Date(action.due_date))}`;
        form.querySelector("#implementation-id").textContent = "CAPA ID " + action.capa_id;
        setCapaUsers(form.elements.actor_id, users, "Select user");
        dialog.showModal();
        dialog.scrollTop = 0;
    };
}
