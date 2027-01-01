// Calendar dates follow the server's UTC day, independent of the viewer's time zone.
const capaDate = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeZone: "UTC" });

function setCapaUsers(select, users, label) {
    select.replaceChildren(new Option(label, ""));
    for (const user of users) select.add(new Option(`${user.user_id} · ${user.name}`, user.user_id));
}

function bindCapaForm(dialog, submit) {
    const form = dialog.querySelector("form");
    const fields = form.querySelector("fieldset");
    const error = form.querySelector(".form-error");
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
        error.textContent = "";
        const button = event.submitter || form.querySelector('[type="submit"]');
        const label = button.textContent;
        fields.disabled = true;
        button.textContent = "Saving…";
        try {
            const message = await submit(data, button);
            if (message) error.textContent = message;
        } catch {
            error.textContent = "Could not confirm the save. Check the CAPA list before trying again.";
        } finally {
            fields.disabled = false;
            button.textContent = label;
        }
    });
    return form;
}

function createCapaDialog(dialog, onResult) {
    dialog.innerHTML = `
    <form>
        <fieldset>
            <div class="ncr-heading">
                <h2 id="capa-title">Add CAPA</h2>
                <button type="button" class="close-dialog" aria-label="Close">&times;</button>
            </div>
            <div class="containment-summary">
                <strong id="capa-item"></strong>
                <div class="rca-context" id="capa-defect"></div>
                <div id="capa-approval"></div>
                <div class="form-note">NCR ID <span id="capa-ncr"></span></div>
            </div>
            <p class="form-note" id="capa-saved" role="status"></p>
            <div class="ncr-fields">
                <div>
                    <label for="capa-type">CAPA type</label>
                    <select class="form-select" name="type" id="capa-type" required autofocus>
                        <option value="">Select type</option>
                        <option value="corrective">Corrective</option>
                        <option value="preventive">Preventive</option>
                    </select>
                </div>
                <div>
                    <label for="capa-due">Due date</label>
                    <input class="form-control" type="date" name="due_date" id="capa-due" required
                           aria-describedby="capa-limit" disabled>
                    <p class="form-note field-hint" id="capa-limit"></p>
                </div>
                <div class="wide">
                    <label for="capa-action">Action description</label>
                    <textarea class="form-control" id="capa-action" name="action" rows="3" required
                              placeholder="Describe what will change to address the cause or prevent recurrence."></textarea>
                </div>
                <div>
                    <label for="capa-owner">Owner</label>
                    <select class="form-select" name="owner" id="capa-owner" required></select>
                </div>
                <div>
                    <label for="capa-actor">Recorded by</label>
                    <select class="form-select" name="actor_id" id="capa-actor" required></select>
                </div>
            </div>
            <p class="form-error" role="alert"></p>
            <div class="ncr-actions">
                <button type="button" class="btn btn-outline-secondary">Cancel</button>
                <button type="submit" class="btn btn-primary">Create CAPA</button>
                <button type="submit" class="btn btn-outline-secondary" id="save-another">Save &amp; Add Another</button>
            </div>
        </fieldset>
    </form>`;
    let report;
    let saved;
    const notice = dialog.querySelector("#capa-saved");
    const form = bindCapaForm(dialog, async (data, button) => {
        data.action = data.action.trim();
        if (!data.action) return "Enter an action description.";
        if (!data.due_date || data.due_date < new Date().toISOString().slice(0, 10)) {
            return "Choose today or a future due date (UTC).";
        }
        const date = capaDate.format(new Date(data.due_date));
        if (!window.confirm(`Create a ${data.type} action for ${report.item_id}, assigned to ${data.owner} and due ${date}?`)) return;
        const url = `/api/v1/ncrs/${encodeURIComponent(report.ncr_id)}/capas`;
        const { status, result } = await postNcrData(url, data);
        if (status !== 201 || !result.capa_id) {
            return result.error || "Could not create the CAPA. Refresh the list and try again.";
        }
        saved++;
        if (button.id === "save-another") {
            reset();
            form.elements.actor_id.value = data.actor_id;
            notice.textContent = "CAPA saved. You can add another action for this NCR.";
            requestAnimationFrame(() => type.focus());
        } else {
            dialog.close();
        }
    });
    const type = form.elements.type;
    const due = form.elements.due_date;
    function updateLimit() {
        due.min = [report.approved_at.slice(0, 10), new Date().toISOString().slice(0, 10)].sort().pop();
        due.max = report.due_limits[type.value] || "";
        const expired = due.max && due.max < due.min;
        due.disabled = !type.value || Boolean(expired);
        if (due.disabled || due.value > due.max || due.value < due.min) due.value = "";
        for (const submit of form.querySelectorAll('[type="submit"]')) submit.disabled = Boolean(expired);
        if (expired) {
            dialog.querySelector("#capa-limit").textContent =
                "The allowed due date window has passed. Contact your quality manager.";
            return;
        }
        dialog.querySelector("#capa-limit").textContent = due.max
            ? `From ${capaDate.format(new Date(due.min))} to ${capaDate.format(new Date(due.max))} (UTC).`
            : "Select a type to see the allowed dates.";
    }
    function reset() {
        form.reset();
        dialog.querySelector(".form-error").textContent = "";
        dialog.querySelector("#capa-title").textContent =
            saved || report.ncr_status === "capa_open" ? "Add another CAPA" : "Add CAPA";
        updateLimit();
        dialog.scrollTop = 0;
    }
    type.addEventListener("change", updateLimit);
    dialog.addEventListener("close", () => {
        if (saved) onResult(`${saved} ${saved === 1 ? "CAPA" : "CAPAs"} created for ${report.item_id}.`);
    });
    return function openCapa(selected, users) {
        report = selected;
        saved = 0;
        notice.textContent = "";
        dialog.querySelector("#capa-item").textContent = report.item_id + " · " + formatLabel(report.root_cause_category);
        dialog.querySelector("#capa-defect").textContent = report.description;
        dialog.querySelector("#capa-ncr").textContent = report.ncr_id;
        dialog.querySelector("#capa-approval").textContent =
            `RCA approved by ${report.approved_by} · ${reportTimestamp.format(new Date(report.approved_at))}`;
        setCapaUsers(form.elements.owner, users, "Select owner");
        setCapaUsers(form.elements.actor_id, users, "Select user");
        reset();
        dialog.showModal();
    };
}
