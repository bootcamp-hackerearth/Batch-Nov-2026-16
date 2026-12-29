// Both forms use the demo accounts seeded by setup_db.py. The API checks active users.
const demoUsers = {
    INS001: "Inspector",
    QE001: "Quality Engineer 1",
    QE002: "Quality Engineer 2",
    QM001: "Quality Manager",
    DO001: "Department Owner 1",
    DO002: "Department Owner 2",
    AUD001: "Auditor"
};

for (const select of document.querySelectorAll("[data-user-select]")) {
    for (const [id, name] of Object.entries(demoUsers)) {
        select.add(new Option(`${id} · ${name}`, id));
    }
}

async function postNcrData(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
        signal: AbortSignal.timeout(15000)
    });
    return { status: response.status, result: await response.json() };
}
