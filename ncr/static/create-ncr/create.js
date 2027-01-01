const createForm = document.querySelector("form");
const createError = document.getElementById("create-error");

function showIdentifierRule() {
    document.getElementById("identifier-note").textContent = createForm.elements.severity.value === "critical"
        ? "Enter a lot ID or serial number. A critical NCR records a hold and alerts the quality manager. Containment is due within 24 hours."
        : "Critical NCRs and final inspection require a lot ID or serial number.";
}
createForm.elements.severity.addEventListener("change", showIdentifierRule);
showIdentifierRule();

createForm.addEventListener("submit", async event => {
    event.preventDefault();
    const fields = createForm.querySelector("fieldset");
    if (fields.disabled) return;

    const data = Object.fromEntries(new FormData(createForm));
    createError.textContent = "";
    if (!data.item_id) {
        createError.textContent = "Load the item catalogue and select an item before submitting.";
        return;
    }
    data.description = data.description.trim();
    data.serial_no = data.serial_no.trim();
    if (!data.description) {
        createError.textContent = "Enter a defect description.";
        createForm.elements.description.focus();
        return;
    }
    data.lot_id = data.lot_id.trim();
    if ((data.source === "final" || data.severity === "critical") && !data.lot_id && !data.serial_no) {
        createError.textContent = "Enter a lot ID or serial number.";
        createForm.elements.lot_id.focus();
        return;
    }

    fields.disabled = true;
    const submit = createForm.querySelector('[type="submit"]');
    submit.textContent = "Raising…";
    try {
        const { status, result } = await postNcrData("/api/v1/ncrs", data);
        if (status === 201 && result.ncr_id) {
            location.replace("../ncr-details/index.html#ncr-" + result.ncr_id);
            return;
        }
        createError.textContent = result.error || "Could not raise the NCR.";
    } catch {
        createError.textContent = "Could not confirm the save. Check NCR Reports before trying again.";
    }
    fields.disabled = false;
    submit.textContent = "Raise NCR";
});
