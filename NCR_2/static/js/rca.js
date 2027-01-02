const form = document.getElementById("rcaForm");
const message = document.getElementById("message");
const ncrIdField = document.getElementById("ncr_id");
const submitButton = form.querySelector("button[type='submit']");

const params = new URLSearchParams(window.location.search);
ncrIdField.value = params.get("ncr_id") || "";

form.addEventListener("submit", async (event) => {

    event.preventDefault();

    const ncrId = ncrIdField.value.trim();

    const method = document.getElementById("method").value;

    const causes = document.getElementById("cause_chain").value
        .split(/\r?\n/)
        .map(cause => cause.trim())
        .filter(cause => cause !== "");

    const data = {
        method: method,
        problem_statement:
            document.getElementById("problem_statement").value.trim(),
        cause_chain: causes,
        root_cause_category:
            document.getElementById("root_cause_category").value
    };

    if (!ncrId || !data.problem_statement || causes.length === 0) {
        message.className = "alert alert-danger mt-3";
        message.textContent = "Please complete all required fields.";
        return;
    }

    if (method === "5why" && causes.length < 3) {
        message.className = "alert alert-danger mt-3";
        message.textContent = "5-Why analysis requires at least 3 causes.";
        return;
    }

    if (!window.confirm("Are you sure you want to save this RCA?")) {
        return;
    }

    submitButton.disabled = true;
    message.className = "mt-3";
    message.textContent = "";

    try {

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

        const result = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(result.error || "Unable to save RCA");
        }

        if (!result.ncr_id) {
            throw new Error("Unexpected API response");
        }

        message.className = "alert alert-success mt-3";
        message.textContent =
            `RCA saved successfully. NCR ID: ${result.ncr_id}. Pending approval.`;

        const approvalLink = document.createElement("a");

        approvalLink.href =
            `/rca/approve?ncr_id=${encodeURIComponent(result.ncr_id)}`;

        approvalLink.className =
            "btn btn-outline-primary btn-sm d-table mt-2";

        approvalLink.textContent = "Review and Approve RCA";

        message.appendChild(approvalLink);    

        form.reset();

    } catch (error) {

        message.className = "alert alert-danger mt-3";
        message.textContent = error.message;

    } finally {

        submitButton.disabled = false;

    }

});