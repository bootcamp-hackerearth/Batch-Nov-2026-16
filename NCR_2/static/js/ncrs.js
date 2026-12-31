const form = document.getElementById("ncrForm");
const message = document.getElementById("message");
const submitButton = form.querySelector("button[type='submit']");

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const data = Object.fromEntries(new FormData(form));

    for (const key in data) {
        data[key] = data[key].trim();
    }

    data.lot_id = data.lot_id || null;
    data.serial_no = data.serial_no || null;

    submitButton.disabled = true;
    message.textContent = "";

    try {
        const response = await fetch("/api/v1/ncrs", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json().catch(() => ({}));

        if (!response.ok) {
            throw new Error(result.error || "Unable to create NCR");
        }

        if (!result.ncr_id) {
            throw new Error("Unexpected API response");
        }

        message.className = "alert alert-success mt-3";
        message.textContent =
            `NCR created successfully! ID: ${result.ncr_id}. Status: ${result.status}`;

        const containmentLink = document.createElement("a");

        containmentLink.href =`/containment?ncr_id=${encodeURIComponent(result.ncr_id)}`;

        containmentLink.className = "btn btn-outline-success btn-sm d-table mt-2";

        containmentLink.textContent = "Record Containment";

        message.appendChild(containmentLink);    

        form.reset();

    } catch (error) {
        message.className = "alert alert-danger mt-3";
        message.textContent = error.message;

    } finally {
        submitButton.disabled = false;
    }
});