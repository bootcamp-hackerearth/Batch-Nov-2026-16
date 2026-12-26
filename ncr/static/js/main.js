const ncrForm = document.getElementById("ncrForm");

if (ncrForm) {

    ncrForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const source = document.getElementById("source").value;
        const lotId = document.getElementById("lot_id").value.trim();
        const serialNo = document.getElementById("serial_no").value.trim();

        const message = document.getElementById("ncrMessage");

        // Final inspection validation
        if (source === "final" && !lotId && !serialNo) {
            message.className = "mt-3 text-danger";
            message.textContent =
                "For final inspection, enter Lot ID or Serial Number.";
            return;
        }

        const formData = new FormData(ncrForm);

        const data = Object.fromEntries(formData.entries());

        // Convert empty optional fields to null
        data.lot_id = data.lot_id || null;
        data.serial_no = data.serial_no || null;

        try {

            const response = await fetch("/api/v1/ncrs", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Failed to create NCR");
            }

            message.className = "mt-3 text-success";

            message.textContent =
                `NCR created successfully! NCR ID: ${result.ncr_id}`;

            ncrForm.reset();

        } catch (error) {

            message.className = "mt-3 text-danger";
            message.textContent = error.message;

        }

    });

}