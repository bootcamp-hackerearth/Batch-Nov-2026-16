const approvalForm = document.getElementById("rcaApprovalForm");

if (approvalForm) {

    approvalForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const ncrId = document
            .getElementById("approval_ncr_id")
            .value.trim();

        const approverId = document
            .getElementById("approver_id")
            .value.trim();

        const message = document.getElementById("approvalMessage");
        const button = document.getElementById("approveRcaBtn");

        if (!ncrId || !approverId) {
            message.className = "mt-3 text-danger";
            message.textContent = "Please enter both NCR ID and Approver ID.";
            return;
        }

        // Confirmation
        const confirmed = confirm(
            "Are you sure you want to approve RCA for this NCR?"
        );

        if (!confirmed) {
            return;
        }

        // Prepare JSON data
        const data = {
            approver_id: approverId
        };

        try {

            button.disabled = true;
            button.textContent = "Approving...";

            message.className = "mt-3 text-muted";
            message.textContent = "Processing RCA approval...";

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

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Failed to approve RCA."
                );
            }

            message.className = "mt-3 text-success";

            message.textContent =
                "RCA successfully approved!";

            approvalForm.reset();

        } catch (error) {

            message.className = "mt-3 text-danger";
            message.textContent = error.message;

        } finally {

            button.disabled = false;
            button.textContent = "Approve RCA";

        }

    });

}