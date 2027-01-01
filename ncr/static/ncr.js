async function populateUserSelect(select) {
    try {
        const users = await appShell.users;
        for (const user of users) select.add(new Option(user.user_id + " · " + user.name, user.user_id));
        if (!users.length) select.options[0].text = "No active users";
    } catch {
        select.options[0].text = "Users unavailable. Reload the page.";
    }
}

document.querySelectorAll("[data-user-select]").forEach(populateUserSelect);

// Validate dynamically created dialogs as well as static forms.
document.addEventListener("submit", event => {
    for (const field of event.target.querySelectorAll("textarea, input[type=text], input:not([type])")) {
        if (field.disabled) continue;
        field.value = field.value.trim();
        const limit = ["serial_no", "evidence_ref"].includes(field.name) ? 160 : 1200;
        const hidden = /[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b\u202a-\u202e\u2066-\u2069\ufeff]/u;
        if ((field.required && !field.value) || field.value.length > limit || hidden.test(field.value)) {
            event.preventDefault();
            event.stopPropagation();
            field.setCustomValidity(!field.value ? "Enter a value." : "Use up to " + limit + " characters without hidden controls.");
            field.reportValidity();
            field.setCustomValidity("");
            return;
        }
    }
}, true);

async function postNcrData(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
        signal: AbortSignal.timeout(15000)
    });
    return { status: response.status, result: await response.json() };
}
