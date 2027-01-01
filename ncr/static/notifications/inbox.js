const kinds = { critical: "Critical NCR", overdue: "Overdue CAPA", effectiveness: "Effectiveness check" };
let alerts = [],
    sequence = 0;
async function inbox() {
    const users = await appShell.users;
    if (!users.length) {
        page.innerHTML = empty("No active users");
        return;
    }
    page.innerHTML =
        heading(
            "Notifications",
            "Alerts for the selected demo account.",
            `<label>Viewing as<select id="recipient">${options(users.map((u) => [u.user_id, u.user_id + " · " + u.name]))}</select></label>`,
        ) +
        `<section class="panel inbox"><div class="split"><div class="flex"><h2>Inbox</h2><span class="pill" id="unread"></span></div><button class="link" data-op="readall" disabled>Mark all as read</button></div>
 <div class="tools"><select id="alert-filter" aria-label="Filter alerts">${options([["all", "All notifications"], ["unread", "Unread only"], ...Object.entries(kinds)])}</select></div><div id="messages" aria-live="polite"></div></section>`;
    $("#recipient").value = appShell.recipient;
    $("#recipient").onchange = (e) => {
        appShell.select(users.find((u) => u.user_id === e.target.value));
        $("#alert-filter").value = "all";
        loadInbox();
    };
    $("#alert-filter").onchange = renderInbox;
    await loadInbox();
}
async function loadInbox() {
    const id = ++sequence;
    $("#messages").textContent = "Loading notifications…";
    $("#unread").textContent = "";
    $("#alert-filter").disabled = true;
    $("[data-op=readall]").disabled = true;
    try {
        const rows = await appShell.get("notifications?actor_id=" + encodeURIComponent(appShell.recipient));
        if (id !== sequence) return;
        alerts = rows;
        renderInbox();
        $("#alert-filter").disabled = false;
    } catch {
        if (id === sequence)
            $("#messages").textContent = "Could not load notifications. Select Refresh to try again.";
    }
}
function renderInbox() {
    const unread = alerts.filter((a) => !a.is_read).length;
    appShell.unread(unread);
    $("#unread").textContent = unread + " unread";
    $("[data-op=readall]").disabled = !unread;
    const f = $("#alert-filter").value;
    $("#messages").innerHTML =
        alerts
            .filter((a) => f === "all" || a.type === f || (f === "unread" && !a.is_read))
            .map((a) => {
                const critical = a.type === "critical",
                    overdue = a.type === "overdue";
                return `<article class="entry ${a.is_read ? "" : "unread"}"><div class="line">${badge(critical ? "alert" : overdue ? "clock" : "target", a.resolved ? "grey" : critical ? "red" : overdue ? "amber" : "")}<div>
    <h3>${kinds[a.type]} ${a.resolved ? pill("Resolved", "green") : ""}</h3><p><strong>${esc(a.item_id)}</strong> · ${esc(a.description)}</p><small>${shortId(a)} · ${esc(a.action || a.message)}</small>
    <div class="choices"><button class="link" data-op="openAlert" data-id="${a.notification_id}">View NCR ${icon("arrow")}</button><button class="ghost" data-op="toggle" data-id="${a.notification_id}">Mark as ${a.is_read ? "unread" : "read"}</button></div></div></div><time>${stamp(a.sent_at)}</time></article>`;
            })
            .join("") || empty("No notifications here", "New alerts for this account will appear here.");
}
page.addEventListener("click", async (event) => {
    const btn = event.target.closest("button[data-op]");
    if (!btn || page.inert) return;
    const { op, id } = btn.dataset;
    const alert = alerts.find((a) => a.notification_id === id);
    page.inert = true;
    try {
        const data =
            op === "readall"
                ? { all: true, read: true }
                : { notification_id: id, read: op === "openAlert" || !alert.is_read };
        const { status, result } = await postNcrData("/api/v1/notifications/read", {
            ...data,
            actor_id: appShell.recipient,
        });
        if (status !== 200) throw new Error(result.error);
        if (op === "openAlert") location.href = reportsUrl + "#ncr-" + alert.ncr_id;
        else await loadInbox();
    } catch {
        toast("Could not update the inbox. Refresh and try again.");
    } finally {
        page.inert = false;
    }
});
inbox().catch(() => {
    page.innerHTML = '<p class="err">Could not load users. Select Refresh to retry.</p>';
});
