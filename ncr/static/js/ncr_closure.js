document.addEventListener("DOMContentLoaded", function () {

    const closureForm = document.getElementById("ncrClosureForm");

    if (!closureForm) return;

    const closeNcrBtn = document.getElementById("closeNcrBtn");
    const closureMessage = document.getElementById("closureMessage");

    closureForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const ncrId = document.getElementById("closure_ncr_id").value.trim();

        const actorId = document.getElementById("closure_actor_id").value.trim();

        const closingNote = document.getElementById("closing_note").value.trim();

        // Confirmation
        if (!confirm(
            "Are you sure you want to close this NCR? This action will change its status to closed."
        )) {
            return;
        }

        const closureData = {
            actor_id: actorId,
            closing_note: closingNote
        };

        closeNcrBtn.disabled = true;
        closeNcrBtn.textContent = "Closing...";

        closureMessage.innerHTML = "";

        try {

            const response = await fetch(
                `/api/v1/ncrs/${encodeURIComponent(ncrId)}/close`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(closureData)
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Failed to close NCR"
                );
            }

            closureMessage.innerHTML = `
                <div class="alert alert-success">
                    NCR closed successfully!<br>
                    Current Status: ${result.status}
                </div>
            `;

            closureForm.reset();

        } catch (error) {

            closureMessage.innerHTML = `
                <div class="alert alert-danger">
                    ${error.message}
                </div>
            `;

        } finally {

            closeNcrBtn.disabled = false;
            closeNcrBtn.textContent = "Close NCR";

        }

    });

});