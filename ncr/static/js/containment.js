const containmentForm = document.getElementById("containmentForm");

if (containmentForm) {

    containmentForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const ncrId = document.getElementById("containment_ncr_id").value.trim();

        const action = document.getElementById("containment_action").value.trim();

        const owner = document.getElementById("containment_owner").value.trim();

        const lotHold = document.getElementById("lot_hold").checked;

        const message = document.getElementById("containmentMessage");

        const button = document.getElementById("containmentBtn");


        // Validate required fields
        if (!ncrId || !action || !owner) {

            message.className = "mt-3 text-danger";

            message.textContent = "Please fill in all required fields.";

            return;
        }


        // Confirmation popup
        const confirmed = confirm(
            "Are you sure you want to record containment for this NCR?"
        );

        if (!confirmed) {
            return;
        }


        // Prepare JSON data
        const data = {
            action: action,
            owner: owner,
            lot_hold: lotHold
        };


        try {

            button.disabled = true;

            button.textContent = "Submitting...";

            message.className = "mt-3 text-muted";

            message.textContent = "Recording containment...";


            // Send POST request
            const response = await fetch(
                `/api/v1/ncrs/${encodeURIComponent(ncrId)}/containment`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify(data)
                }
            );


            const result = await response.json();


            // Handle late containment
            if (response.status === 422 && result.status === "contained") {

                message.className = "mt-3 text-warning";

                message.textContent = result.message ||
                    "Containment recorded after deadline.";

                containmentForm.reset();

                return;
            }


            // Handle API errors
            if (!response.ok) {

                throw new Error(
                    result.error || "Failed to record containment."
                );

            }


            // Success message
            message.className = "mt-3 text-success";

            message.textContent =
                "Containment successfully recorded! NCR status is now contained.";

            containmentForm.reset();


        } catch (error) {

            // Error message
            message.className = "mt-3 text-danger";

            message.textContent = error.message;


        } finally {

            button.disabled = false;

            button.textContent = "Record Containment";

        }

    });

}