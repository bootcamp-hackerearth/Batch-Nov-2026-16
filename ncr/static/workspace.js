"use strict";
const $ = (selector) => document.querySelector(selector);
const page = $("#page"),
    modal = $("#modal");
const { icon } = appShell;
const badge = (key, color = "") => `<span class="symbol ${color}">${icon(key)}</span>`;
const esc = (value) =>
    String(value ?? "").replace(
        /[&<>"']/g,
        (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
    );
const pill = (name, tone = "") => `<span class="pill ${tone}">${esc(name)}</span>`;
const date = (t) =>
    new Date(t).toLocaleDateString("en-GB", {
        day: "numeric",
        month: "short",
        year: "numeric",
        timeZone: "UTC",
    });
const stamp = (t) => new Date(t).toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short" });
const label = (value) => value?.replaceAll("_", " ").replace(/^./, (c) => c.toUpperCase());
const shortId = (r) => "NCR-" + r.ncr_id.slice(0, 8).toUpperCase();
const statuses = {
    open: "Open",
    contained: "Contained",
    investigating: "Investigating",
    capa_open: "CAPA open",
    verifying: "Verifying",
    closed: "Closed",
};
const colors = { open: "amber", investigating: "violet", closed: "green" };
const statusBadge = (r) =>
    r.can_close ? pill("Ready to close", "green") : pill(statuses[r.status], colors[r.status] || "");
const heading = (title, hint = "", extra = "") =>
    `<div class="heading"><div><h1>${title}</h1>${hint ? `<p>${hint}</p>` : ""}</div>${extra}</div>`;
const empty = (text, sub = "") => `<div class="empty">${icon("check")}<strong>${text}</strong>${sub}</div>`;
const options = (entries) =>
    entries.map(([id, name]) => `<option value="${esc(id)}">${esc(name)}</option>`).join("");
const dataList = (fields) =>
    `<dl>${fields
        .filter(([, v]) => v != null && v !== "")
        .map(([key, value]) => `<div><dt>${key}</dt><dd>${esc(value)}</dd></div>`)
        .join("")}</dl>`;
const info = (r) =>
    `<div class="info"><div class="split"><strong>${esc(r.item_id)} · ${shortId(r)}</strong>${statusBadge(r)}</div><p>${esc(r.description)}</p></div>`;
const active = (r) => r.status !== "closed";
const lateActions = (r) => r.capas.filter((a) => a.overdue);
const overdue = (r) => r.late_hold || lateActions(r).length > 0;
const needsAction = (r) =>
    overdue(r) || (r.status === "open" && r.severity === "critical") || r.capas.some((a) => a.can_verify);
const reportsUrl = "/static/ncr-details/index.html";
let reports = [],
    repeatGroups = [],
    toastTimer;
function toast(message) {
    clearTimeout(toastTimer);
    $(".save-message").textContent = message;
    toastTimer = setTimeout(() => ($(".save-message").textContent = ""), 5000);
}
function openModal(title, body) {
    modal.innerHTML = `<div class="split"><h2 id="modal-title">${title}</h2><button class="ghost" aria-label="Close dialog" data-op="cancel">${icon("x")}</button></div><div class="pad">${body}</div>`;
    if (!modal.open) modal.showModal();
    else modal.querySelector(".ghost").focus();
    modal.scrollTop = 0;
}
function actionButton(r, inside = false) {
    const id = r.ncr_id;
    const link = (path, text, target = "ncr-" + id) =>
        `<a class="btn small" href="/static/${path}#${target}" aria-label="${text} for ${shortId(r)}">${text}</a>`;
    if (r.can_close)
        return `<button class="small solid" data-op="close" data-id="${id}" aria-label="Close NCR for ${shortId(r)}" aria-haspopup="dialog">Close NCR</button>`;
    if (r.status === "open") return link("containment/index.html?start=contain", "Containment");
    if (r.status === "contained") return link("rca/index.html?view=pending&start=rca", "Add RCA");
    if (r.status === "investigating") {
        if (r.rca_status === "approved") return link("rca/index.html?start=capa", "Add CAPA");
        if (r.rca_status === "needs_revision") return link("rca/index.html?start=rca", "Revise RCA");
        if (r.rca_status === "pending")
            return link("rca/index.html?view=approval&start=review", "Review RCA");
    }
    if (r.status === "capa_open") {
        const action = r.capas.find((a) => ["open", "in_progress"].includes(a.status));
        if (action)
            return link(
                "capa/index.html?view=implementation&start=implement",
                action.status === "open" ? "Implement" : "Reimplement",
                "capa-" + action.capa_id,
            );
    }
    const check = r.capas.find((a) => a.can_verify);
    if (check)
        return link(
            "effectiveness/index.html?view=verification&start=verify",
            "Verify",
            "capa-" + check.capa_id,
        );
    return inside
        ? ""
        : `<button class="link" data-op="detail" data-id="${id}">${r.status === "verifying" ? "View checks" : "View details"}</button>`;
}
function table(list) {
    if (!list.length) return empty("No matching reports", "Try another search or filter.");
    return `<table class="table align-middle" aria-label="Non-conformance reports"><thead><tr><th scope="col">Item and defect</th><th scope="col">Severity</th><th scope="col">Status</th><th scope="col">Detected</th><th scope="col">Action</th></tr></thead><tbody>${list
        .map(
            (r) => `
 <tr>
 <td><button class="link" data-op="detail" data-id="${r.ncr_id}">${esc(r.item_id)} · ${shortId(r)}</button><div class="desc">${esc(r.description)}</div></td>
 <td><span class="severity ${esc(r.severity)}"><i class="dot"></i>${esc(label(r.severity))}</span></td>
 <td>${statusBadge(r)}</td><td><time>${date(r.detected_at)}</time></td><td>${actionButton(r)}</td>
 </tr>`,
        )
        .join("")}</tbody></table>`;
}
function detail(r) {
    const note =
        r.status === "open"
            ? "Containment due " + stamp(r.containment_due) + (r.lot_hold ? " · Automatic hold recorded" : "")
            : r.status === "verifying" && !r.can_close
              ? "Each action must be verified effective before closure."
              : "";
    openModal(
        "NCR details",
        info(r) +
            (note ? `<p class="note">${note}</p>` : "") +
            dataList([
                ["NCR ID", r.ncr_id],
                ["Source", label(r.source)],
                ["Severity", label(r.severity)],
                ["Detected", stamp(r.detected_at) + " · " + r.detected_by],
                ["Quantity", r.quantity],
                ["Lot ID", r.lot_id],
                ["Serial no.", r.serial_no],
                ["Containment", r.containment],
                ["Owner", r.owner],
                ["Lot hold", r.lot_hold == null ? null : r.lot_hold ? "Yes" : "No"],
                ["RCA category", label(r.root_cause_category)],
                ["Problem", r.problem_statement],
                ["Causes", r.cause_chain?.join("\n")],
                ["RCA approver", r.approved_by],
                ["Closed by", r.closed_by],
                ["Closed on", r.closed_at && stamp(r.closed_at)],
                ["Closing note", r.closing_note],
            ]) +
            r.capas
                .map(
                    (a) =>
                        `<h3>${esc(label(a.type))} action</h3>` +
                        dataList([
                            ["CAPA ID", a.capa_id],
                            ["Action", a.action],
                            ["Owner", a.owner],
                            ["Due date", date(a.due_date)],
                            ["Implemented", a.implemented_at && stamp(a.implemented_at)],
                            [
                                "Evidence",
                                a.effectiveness_result ? a.implementation_evidence_ref : a.evidence_ref,
                            ],
                            ["Check due", a.effectiveness_check_due && date(a.effectiveness_check_due)],
                            ["Result", label(a.effectiveness_result)],
                            ["Verification", a.effectiveness_result && a.evidence_ref],
                            ["Status", label(a.status)],
                        ]),
                )
                .join("") +
            `<div class="end"><button data-op="cancel">Done</button>${r.status === "capa_open" ? `<a class="btn" href="/static/rca/index.html?start=capa#ncr-${r.ncr_id}">Add CAPA</a>` : ""}${actionButton(r, true)}</div>`,
    );
}
async function closeDialog(r) {
    if (!r.can_close) return;
    const users = await appShell.users;
    const managers = users
        .filter((u) => u.role === "quality_manager")
        .map((u) => [u.user_id, u.user_id + " · " + u.name]);
    const count = r.capas.length;
    openModal(
        "Close NCR",
        info(r) +
            `<form><fieldset>
 <h3>Closure checks</h3>
 ${["Containment completed", "RCA approved by " + r.approved_by, count + " of " + count + " CAPAs verified effective"].map((text) => `<div class="check">${icon("check")}${esc(text)}</div>`).join("")}
 <details><summary>Review evidence</summary>${r.capas
     .map((a) =>
         dataList([
             ["Action", a.action],
             ["Verified by", a.verified_by],
             ["Evidence", a.evidence_ref],
         ]),
     )
     .join("")}</details>
 <div class="fields">
 <label class="wide">Quality manager<select name="actor_id" required><option value="">${managers.length ? "Select…" : "No active quality manager"}</option>${options(managers)}</select></label>
 <label class="wide">Closing note<textarea name="closing_note" maxlength="1200" required placeholder="Summarize why the issue can be closed."></textarea></label>
 <p class="wide">This closes the NCR and all linked CAPAs.</p></div>
 <p class="err" role="alert"></p>
 <div class="end"><button type="button" data-op="cancel">Cancel</button><button type="submit" class="solid" ${managers.length ? "" : "disabled"}>Close NCR</button></div>
 </fieldset></form>`,
    );
    const form = modal.querySelector("form");
    form.onsubmit = async (event) => {
        event.preventDefault();
        const fields = form.querySelector("fieldset"),
            error = form.querySelector(".err");
        if (fields.disabled || !confirm("Close " + shortId(r) + " and all linked CAPAs?")) return;
        const data = Object.fromEntries(new FormData(form));
        fields.disabled = true;
        modal.querySelector(".ghost").disabled = true;
        error.textContent = "Closing…";
        try {
            const { status, result } = await postNcrData("/api/v1/ncrs/" + r.ncr_id + "/close", data);
            if (status !== 200 || result.status !== "closed") {
                error.textContent = result.error || "Could not close this report. Refresh and try again.";
                return;
            }
            modal.close();
            history.replaceState(null, "", location.pathname + location.search);
            toast(shortId(r) + " and linked CAPAs closed.");
            await loadRegister();
        } catch {
            error.textContent = "Could not confirm closure. Refresh the reports before retrying.";
        } finally {
            fields.disabled = false;
            modal.querySelector(".ghost").disabled = false;
        }
    };
}
modal.addEventListener("cancel", (event) => {
    if (modal.querySelector("fieldset:disabled")) event.preventDefault();
});
document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-op]");
    if (!button) return;
    const { op, id } = button.dataset;
    if (op === "cancel") modal.close();
    if (op === "detail") detail(reports.find((r) => r.ncr_id === id));
    if (op === "close")
        closeDialog(reports.find((r) => r.ncr_id === id)).catch(() =>
            toast("Could not load managers. Refresh to try again."),
        );
});
async function loadRegister() {
    $("#refresh").disabled = true;
    page.inert = true;
    try {
        const withGroups = document.body.dataset.view !== "ncr-details";
        const [rows, groups] = await Promise.all([
            appShell.get("reports/register"),
            withGroups ? appShell.get("reports/repeats?days=180") : [],
        ]);
        reports = rows;
        const index = new Map(rows.map((r) => [r.ncr_id, r]));
        repeatGroups = groups
            .map((g) =>
                g.ncr_ids.map((id) => index.get(id)).filter((r) => r?.root_cause_category === g.category),
            )
            .filter((group) => group.length > 1);
        renderPage();
        const target = index.get(location.hash.slice(5));
        if (target) detail(target);
    } catch {
        page.innerHTML = '<p class="err" role="alert">Could not load reports. Select Refresh to retry.</p>';
    } finally {
        page.inert = false;
        $("#refresh").disabled = false;
    }
}
$("#refresh").onclick = () => location.reload();
window.addEventListener("pageshow", (event) => {
    if (event.persisted) location.reload();
});
