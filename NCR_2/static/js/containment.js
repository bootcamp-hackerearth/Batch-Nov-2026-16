const form = document.getElementById("containmentForm");
const message = document.getElementById("message");
const ncrIdField = document.getElementById("ncr_id");
const submitButton = form.querySelector("button[type='submit']");

const params = new URLSearchParams(window.location.search);
ncrIdField.value = params.get("ncr_id") || "";

form.addEventListener("submit", async (event) => {

    event.preventDefault();

    const ncrId = ncrIdField.value.trim();

    const data = {
        action: document.getElementById("action").value.trim(),
        owner: document.getElementById("owner").value.trim(),
        lot_hold: document.getElementById("lot_hold").checked
    };

    if (!ncrId || !data.action || !data.owner) {
        message.className = "alert alert-danger mt-3";
        message.textContent = "Please complete all required fields.";
        return;
    }

    if (!window.confirm("Are you sure you want to record containment?")) {
        return;
    }

    submitButton.disabled = true;
    message.className = "mt-3";
    message.textContent = "";

    try {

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

        const result = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(result.error || "Unable to record containment");
        }

        if (!result.ncr_id) {
            throw new Error("Unexpected API response");
        }

        message.className = result.late
            ? "alert alert-warning mt-3"
            : "alert alert-success mt-3";

        message.textContent =
            `Containment recorded successfully. Status: ${result.status}.`;

        if (result.late) {
            message.textContent += " Containment deadline exceeded.";
        }

        if (result.status === "contained") {
            

            const rcaLink = document.createElement("a");

            rcaLink.href =
                `/rca?ncr_id=${encodeURIComponent(result.ncr_id)}`;

            rcaLink.className =
                "btn btn-outline-primary btn-sm d-table mt-2";

            rcaLink.textContent = "Perform RCA";

            message.appendChild(rcaLink);
        }


        form.reset();

    } catch (error) {

        message.className = "alert alert-danger mt-3";
        message.textContent = error.message;

    } finally {

        submitButton.disabled = false;

    }

});