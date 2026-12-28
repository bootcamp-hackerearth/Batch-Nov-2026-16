document.addEventListener("DOMContentLoaded", function () {

    const capaForm = document.getElementById("capaForm");

    if (!capaForm) return;

    const capaBtn = document.getElementById("capaBtn");
    const capaMessage = document.getElementById("capaMessage");

    capaForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const ncrId = document.getElementById("capa_ncr_id").value.trim();

        const capaData = {
            type: document.getElementById("capa_type").value,
            action: document.getElementById("capa_action").value.trim(),
            owner: document.getElementById("capa_owner").value.trim(),
            due_date: document.getElementById("capa_due_date").value
        };

        // Confirmation
        if (!confirm("Are you sure you want to create this CAPA?")) {
            return;
        }

        capaBtn.disabled = true;
        capaBtn.textContent = "Creating...";

        capaMessage.innerHTML = "";

        try {

            const response = await fetch(
                `/api/v1/ncrs/${encodeURIComponent(ncrId)}/capas`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(capaData)
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Failed to create CAPA");
            }

            capaMessage.innerHTML = `
                <div class="alert alert-success">
                    CAPA created successfully!<br>
                    CAPA ID: ${result.capa_id}
                </div>
            `;

            capaForm.reset();

        } catch (error) {

            capaMessage.innerHTML = `
                <div class="alert alert-danger">
                    ${error.message}
                </div>
            `;

        } finally {

            capaBtn.disabled = false;
            capaBtn.textContent = "Create CAPA";

        }

    });

});