function createVerificationDialog(dialog, onResult) {
    let report, action;
    const outcome = dialog.querySelector("#check-outcome");
    const form = bindCapaForm(dialog, async data => {
        data.evidence_ref = data.evidence_ref.trim();
        if (!data.evidence_ref) return "Enter an evidence reference.";
        const effective = data.result === "effective";
        const prompt = `Record “${formatLabel(data.result)}” for ${report.item_id} as ${data.actor_id}?\n\n${outcome.textContent}`;
        if (!window.confirm(prompt)) return;
        const url = `/api/v1/capas/${encodeURIComponent(action.capa_id)}/effectiveness`;
        const { status, result } = await postNcrData(url, data);
        if (status !== 200 || result.status !== (effective ? "verified" : "in_progress")) {
            return result.error || "Could not confirm the result. Refresh the list before trying again.";
        }
        dialog.close();
        onResult(report, effective);
    });

    function updateOutcome() {
        const result = form.elements.result.value;
        outcome.dataset.warning = result === "not_effective";
        outcome.textContent = result === "not_effective"
            ? "This reopens the investigation and returns the CAPA to In progress. Revise the RCA and obtain approval before implementing again."
            : result === "effective"
                ? "This verifies the CAPA. The quality manager can close the NCR once all actions are verified."
                : "Only the assigned CAPA owner can verify this action.";
    }
    form.elements.result.addEventListener("change", updateOutcome);

    return function openVerification(selected, capa, users) {
        report = selected;
        action = capa;
        form.reset();
        updateOutcome();
        dialog.querySelector("#check-item").textContent = report.item_id + " · " + formatLabel(action.type);
        dialog.querySelector("#check-action").textContent = action.action;
        dialog.querySelector("#check-dates").textContent = "Implemented " + reportTimestamp.format(new Date(action.implemented_at))
            + " · Check due " + capaDate.format(new Date(action.effectiveness_check_due)) + " UTC";
        dialog.querySelector("#implementation-evidence").textContent = "Implementation evidence · " + action.evidence_ref;
        dialog.querySelector("#check-id").textContent = "CAPA ID " + action.capa_id;
        const owner = users.find(user => user.user_id === action.owner);
        const verifier = form.elements.actor_id;
        verifier.replaceChildren(new Option(owner ? owner.user_id + " · " + owner.name : action.owner, owner ? owner.user_id : ""));
        form.querySelector('[type="submit"]').disabled = !owner;
        form.querySelector(".form-error").textContent = owner ? "" : "The assigned owner is inactive and cannot verify this CAPA.";
        dialog.showModal();
    };
}
