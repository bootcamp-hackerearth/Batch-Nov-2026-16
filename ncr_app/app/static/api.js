async function api(url, method = "GET", body = null) {
    const options = {
        method: method,
        headers: {
            "Content-Type": "application/json"
        }
    };

    if (body) {
        options.body = JSON.stringify(body);
    }

    const response = await fetch("/api/v1" + url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error);
    }

    return data;
}


function showMessage(text, type) {
    const box =document.getElementById("message");
    box.className ="alert alert-" + type;
    box.textContent =text;
    window.scrollTo(0, 0);
}

function addRow(tableBody, values) {
    const row =tableBody.insertRow();
    for (const value of values){
        row.insertCell().textContent =value;
    }
    return row;
}

function onSubmit(formId, action) {
    const form =document.getElementById(formId);
    form.addEventListener("submit", async (event) =>{
        event.preventDefault();
        const data =Object.fromEntries(new FormData(form));
        try {
            await action(data);
        } catch (error) {
            showMessage(error.message, "danger");
        }
    });
}
