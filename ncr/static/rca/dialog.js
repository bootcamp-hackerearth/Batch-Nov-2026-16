function createRcaDialog(dialog, onResult) {
    dialog.innerHTML = `
    <form id="rca-form">
        <fieldset>
            <div class="ncr-heading">
                <h2 id="rca-title">Add RCA</h2>
                <button type="button" class="close-dialog" aria-label="Close">&times;</button>
            </div>
            <div class="containment-summary">
                <strong id="rca-item"></strong>
                <div class="rca-context">
                    <div id="rca-defect"></div>
                    <strong>Containment</strong> <span id="rca-action"></span>
                </div>
                <div class="form-note">NCR ID <span id="rca-id"></span></div>
            </div>
            <div class="ncr-fields">
                <div>
                    <label for="rca-method">RCA method</label>
                    <select id="rca-method" class="form-select" name="method" required autofocus>
                        <option value="5why">5 Whys</option>
                        <option value="fishbone">Fishbone</option>
                    </select>
                </div>
                <div>
                    <label for="rca-category">Root cause category</label>
                    <select id="rca-category" class="form-select" name="root_cause_category" required>
                        <option value="">Select category</option>
                        <option value="man">Man</option>
                        <option value="machine">Machine</option>
                        <option value="material">Material</option>
                        <option value="method">Method</option>
                        <option value="measurement">Measurement</option>
                        <option value="environment">Environment</option>
                    </select>
                </div>
                <div>
                    <label for="rca-author">Recorded by</label>
                    <select id="rca-author" class="form-select" name="actor_id" required>
                        <option value="">Select user</option>
                    </select>
                </div>
                <div class="wide">
                    <label for="rca-problem">Problem statement</label>
                    <textarea id="rca-problem" name="problem_statement" class="form-control" rows="2"
                              placeholder="Describe what happened, where and when." required></textarea>
                </div>
                <div class="wide">
                    <div class="ncr-heading">
                        <h3 id="cause-title"></h3>
                        <button type="button" id="add-cause">+ Add cause</button>
                    </div>
                    <div id="rca-causes" role="group" aria-labelledby="cause-title"></div>
                </div>
            </div>
            <p class="form-error" role="alert"></p>
            <div class="ncr-actions">
                <button type="button" class="btn btn-outline-secondary">Cancel</button>
                <button type="submit" class="btn btn-primary">Create RCA</button>
            </div>
        </fieldset>
    </form>`;

    const form = dialog.querySelector("form");
    const fields = form.querySelector("fieldset");
    const error = form.querySelector(".form-error");
    const save = form.querySelector('[type="submit"]');
    const method = form.elements.method;
    const causes = form.querySelector("#rca-causes");
    const addCause = form.querySelector("#add-cause");
    populateUserSelect(form.elements.actor_id);
    let selectedReport;
    let whyRows, fishboneRows;

    function causeRow(label, required, value = "") {
        const row = document.createElement("div");
        row.className = "cause-row";
        const input = document.createElement("input");
        input.name = "cause_chain";
        input.value = value;
        input.required = required;
        input.className = "form-control";
        const caption = document.createElement("label");
        caption.textContent = label;
        caption.append(input);
        row.append(caption);
        return row;
    }

    function showCauses() {
        const fiveWhys = method.value === "5why";
        form.querySelector("#cause-title").textContent = fiveWhys
            ? "Cause chain (first 3 required)" : "Contributing causes";
        addCause.hidden = fiveWhys;
        causes.replaceChildren(...(fiveWhys ? whyRows : fishboneRows));
    }

    function fishboneRow(value, index) {
        const row = causeRow("Cause", true, value);
        if (index === 0) return row;
        const remove = document.createElement("button");
        remove.type = "button";
        remove.textContent = "Remove";
        remove.addEventListener("click", () => {
            fishboneRows.splice(fishboneRows.indexOf(row), 1);
            row.remove();
            addCause.focus();
        });
        row.append(remove);
        return row;
    }

    method.addEventListener("change", showCauses);
    addCause.addEventListener("click", () => {
        const row = fishboneRow("", fishboneRows.length);
        fishboneRows.push(row);
        causes.append(row);
        row.querySelector("input").focus();
    });

    for (const button of form.querySelectorAll(".close-dialog, .btn-outline-secondary")) {
        button.addEventListener("click", () => dialog.close());
    }
    dialog.addEventListener("cancel", event => {
        if (fields.disabled) event.preventDefault();
    });

    form.addEventListener("submit", async event => {
        event.preventDefault();
        if (fields.disabled) return;
        error.textContent = "";
        const problem = form.elements.problem_statement.value.trim();
        if (!problem) {
            error.textContent = "Enter a problem statement.";
            form.elements.problem_statement.focus();
            return;
        }
        const inputs = [...causes.querySelectorAll("input")];
        const chain = inputs.map(input => input.value.trim());
        const missing = inputs.find((input, index) => !chain[index] &&
            (input.required || chain[index + 1]));
        if (missing) {
            error.textContent = "Complete the cause chain without leaving gaps.";
            missing.focus();
            return;
        }

        const data = {
            method: method.value,
            problem_statement: problem,
            cause_chain: chain.filter(Boolean),
            root_cause_category: form.elements.root_cause_category.value,
            actor_id: form.elements.actor_id.value
        };
        fields.disabled = true;
        const label = save.textContent;
        save.textContent = "Saving…";
        let saved;
        try {
            const url = `/api/v1/ncrs/${encodeURIComponent(selectedReport.ncr_id)}/rca`;
            const { status, result } = await postNcrData(url, data);
            saved = status === 201 && result.status === "investigating";
            if (!saved && status !== 404 && status !== 409) {
                error.textContent = result.error || "Could not save the RCA.";
                return;
            }
        } catch {
            error.textContent = "Could not confirm the save. Refresh the list before retrying.";
            return;
        } finally {
            fields.disabled = false;
            save.textContent = label;
        }
        dialog.close();
        onResult(selectedReport, saved);
    });

    return function openRca(report) {
        selectedReport = report;
        form.reset();
        error.textContent = "";
        form.querySelector("#rca-item").textContent = report.item_id;
        form.querySelector("#rca-defect").textContent = report.description;
        form.querySelector("#rca-action").textContent = report.action;
        form.querySelector("#rca-id").textContent = report.ncr_id;
        const revising = report.rca_status === "needs_revision";
        form.querySelector("#rca-title").textContent = revising ? "Revise RCA" : "Add RCA";
        save.textContent = revising ? "Submit revision" : "Create RCA";
        if (revising) {
            method.value = report.method;
            form.elements.problem_statement.value = report.problem_statement;
            form.elements.root_cause_category.value = report.root_cause_category;
        }
        const whys = revising && report.method === "5why" ? report.cause_chain : [];
        const fishbone = revising && report.method === "fishbone" ? report.cause_chain : [""];
        whyRows = Array.from({ length: Math.max(5, whys.length) }, (_, i) =>
            causeRow(`Why ${i + 1}`, i < 3, whys[i]));
        fishboneRows = fishbone.map(fishboneRow);
        showCauses();
        dialog.showModal();
        dialog.scrollTop = 0;
    };
}
