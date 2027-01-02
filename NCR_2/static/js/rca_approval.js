const form = document.getElementById("rcaApprovalForm");
const message = document.getElementById("message");
const ncrIdField = document.getElementById("ncr_id");
const submitButton = form.querySelector("button[type='submit']");

const params = new URLSearchParams(window.location.search);
ncrIdField.value = params.get("ncr_id") || "";

form.addEventListener("submit", async (event) => {

    event.preventDefault();

    const ncrId = ncrIdField.value.trim();

    const data = {
        approver: document.getElementById("approver").value.trim()
    };

    if (!ncrId || !data.approver) {

        message.className = "alert alert-danger mt-3";
        message.textContent = "Please complete all required fields.";
        return;

    }

    if (!window.confirm("Have you reviewed the RCA and confirmed its approval?")) {
        return;
    }

    submitButton.disabled = true;
    message.className = "mt-3";
    message.textContent = "";

    try {

        const response = await fetch(
            `/api/v1/ncrs/${encodeURIComponent(ncrId)}/rca/approve`,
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
            throw new Error(result.error || "Unable to approve RCA");
        }

        if (!result.ncr_id || !result.approved_by) {
            throw new Error("Unexpected API response");
        }

        message.className = "alert alert-success mt-3";

        message.textContent =
            `RCA approved successfully by ${result.approved_by}.`;

        form.reset();

    } catch (error) {

        message.className = "alert alert-danger mt-3";
        message.textContent = error.message;

    } finally {

        submitButton.disabled = false;

    }

});