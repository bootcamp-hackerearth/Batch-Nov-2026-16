const notice = document.getElementById("report-notice");
const dialog = document.getElementById("containment-dialog");
dialog.innerHTML = `
<form id="containment-form">
    <fieldset>
        <div class="ncr-heading">
            <h2 id="containment-title">Record containment</h2>
            <button type="button" class="close-dialog" aria-label="Close">&times;</button>
        </div>
        <div class="containment-summary">
            <strong id="containment-item"></strong>
            <span id="containment-severity" class="report-severity"></span>
            <div id="containment-defect"></div>
            <div class="form-note">NCR ID <span id="containment-id"></span></div>
        </div>
        <div class="ncr-fields">
            <div class="wide">
                <label for="action">Containment action</label>
                <textarea id="action" class="form-control" name="action" rows="3" required
                          placeholder="Describe how the defect was contained." autofocus></textarea>
            </div>
            <div class="wide">
                <label for="owner">Owner</label>
                <select id="owner" class="form-select" name="owner" data-user-select required>
                    <option value="">Select owner</option>
                </select>
            </div>
            <div class="wide">
                <label for="actor_id">Recorded by</label>
                <select id="actor_id" class="form-select" name="actor_id" data-user-select required>
                    <option value="">Select user</option>
                </select>
            </div>
        </div>
        <label class="lot-hold">
            <input type="checkbox" id="lot_hold" name="lot_hold">
            <span id="hold-label">Place lot on hold</span>
        </label>
        <p id="containment-error" class="form-error" role="alert"></p>
        <div class="ncr-actions">
            <button type="button" class="btn btn-outline-secondary">Cancel</button>
            <button type="submit" class="btn btn-primary">Record containment</button>
        </div>
    </fieldset>
</form>`;
dialog.querySelectorAll("[data-user-select]").forEach(populateUserSelect);

const form = document.getElementById("containment-form");
const fields = form.querySelector("fieldset");
const saveButton = form.querySelector('[type="submit"]');
const formError = document.getElementById("containment-error");
let selectedReport;
let onResult;

function openContainment(report, callback) {
    onResult = callback;
    selectedReport = report;
    form.reset();
    formError.textContent = "";
    document.getElementById("containment-item").textContent = report.item_id;
    document.getElementById("containment-id").textContent = report.ncr_id;
    document.getElementById("containment-defect").textContent = report.description;
    const severity = document.getElementById("containment-severity");
    severity.textContent = formatLabel(report.severity);
    severity.dataset.severity = report.severity;

    const critical = report.severity === "critical";
    form.elements.lot_hold.checked = critical;
    form.elements.lot_hold.disabled = critical;
    document.getElementById("hold-label").textContent = critical
        ? "Lot already on hold for this critical NCR" : "Place lot on hold";
    dialog.showModal();
}

for (const button of form.querySelectorAll('[type="button"]')) {
    button.addEventListener("click", () => dialog.close());
}
dialog.addEventListener("cancel", event => {
    if (fields.disabled) event.preventDefault();
});

form.addEventListener("submit", async event => {
    event.preventDefault();
    if (fields.disabled) return;
    const data = Object.fromEntries(new FormData(form));
    data.action = data.action.trim();
    data.lot_hold = form.elements.lot_hold.checked;
    if (!data.action) {
        formError.textContent = "Describe the containment action.";
        form.elements.action.focus();
        return;
    }

    const report = selectedReport;
    formError.textContent = "";
    fields.disabled = true;
    saveButton.textContent = "Saving…";
    try {
        const url = `/api/v1/ncrs/${encodeURIComponent(report.ncr_id)}/containment`;
        const { status, result } = await postNcrData(url, data);
        // The API commits late containment before returning 422.
        const late = status === 422 && result.late === true;
        const saved = (status === 200 || late) && result.status === "contained";
        if (!saved && status !== 409 && status !== 404) {
            formError.textContent = result.error || "Could not record containment.";
            return;
        }

        dialog.close();
        notice.dataset.warning = late || !saved;
        notice.textContent = saved
            ? `Containment recorded for ${report.item_id}${late ? " after the deadline" : ""}.`
            : "This NCR is no longer open or available. Check the updated list.";
        notice.scrollIntoView({ block: "nearest" });
        onResult(report, saved);
    } catch {
        formError.textContent = "Could not confirm the save. Refresh the list before retrying.";
    } finally {
        fields.disabled = false;
        saveButton.textContent = "Record containment";
    }
});
