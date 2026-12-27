const rcaForm = document.getElementById("rcaForm");

if (rcaForm) {

    rcaForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const ncrId = document.getElementById("rca_ncr_id").value.trim();
        const method = document.getElementById("rca_method").value;
        const problemStatement = document.getElementById("problem_statement").value.trim();

        const causeChain = document.getElementById("cause_chain")
            .value
            .split("\n")
            .map(cause => cause.trim())
            .filter(cause => cause !== "");

        const rootCauseCategory = document.getElementById("root_cause_category").value;

        const message = document.getElementById("rcaMessage");
        const button = document.getElementById("rcaBtn");

        // Validate 5 Why requirement
        if (method === "5why" && causeChain.length < 3) {
            message.className = "mt-3 text-danger";
            message.textContent = "5 Why analysis requires at least 3 causes.";
            return;
        }

        // Confirmation
        const confirmed = confirm(
            "Are you sure you want to save RCA for this NCR?"
        );

        if (!confirmed) {
            return;
        }

        // Prepare JSON data
        const data = {
            method: method,
            problem_statement: problemStatement,
            cause_chain: causeChain,
            root_cause_category: rootCauseCategory
        };

        try {

            button.disabled = true;
            button.textContent = "Saving...";

            message.className = "mt-3 text-muted";
            message.textContent = "Saving Root Cause Analysis...";

            const response = await fetch(
                `/api/v1/ncrs/${encodeURIComponent(ncrId)}/rca`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(data)
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Failed to save RCA."
                );
            }

            message.className = "mt-3 text-success";

            message.textContent =
                "RCA successfully saved! NCR status is now investigating.";

            rcaForm.reset();

        } catch (error) {

            message.className = "mt-3 text-danger";
            message.textContent = error.message;

        } finally {

            button.disabled = false;
            button.textContent = "Save Root Cause Analysis";

        }

    });

}