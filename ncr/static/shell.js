const appShell = (() => {
    const paths = {
        logo: "M5 3h10l4 4v14H5z M14 3v5h5 M8 14l3 3 5-6",
        home: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
        bell: "M5 10a7 7 0 0 1 14 0c0 4 1 6 2 7H3c1-1 2-3 2-7M10 21h4",
        file: "M5 3h10l4 4v14H5z M14 3v5h5 M9 12h6m-6 4h4",
        hold: "M12 2l8 3v6c0 5-4 9-8 11-4-2-8-6-8-11V5z M9 11l2 2 4-4",
        search: "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6",
        capa: "M8 5H4v16h16V5h-4 M8 3h8v4H8z M8 12h8M8 16h6",
        target: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 12h.1",
        audit: "M3 5v5h5M3 10a9 9 0 1 1 2 8M12 7v5l3 2",
        check: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M8 12l3 3 5-6",
        arrow: "M9 6l6 6-6 6",
        plus: "M5 12h14M12 5v14",
        x: "M6 6l12 12M18 6L6 18",
        alert: "M12 3L2 21h20z M12 9v5 M12 17v.1",
        repeat: "M17 2l4 4-4 4M3 10a4 4 0 0 1 4-4h14M7 22l-4-4 4-4m14 0a4 4 0 0 1-4 4H3",
        clock: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M12 7v5l3 2",
    };
    const icon = (k) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[k]}"/></svg>`;

    const navItems = [
        ["home", "home", "Overview"],
        ["notifications", "bell", "Notifications"],
        ["ncr", "file", "NCR"],
        ["containment", "hold", "Containment"],
        ["rca", "search", "Root cause analysis"],
        ["capa", "capa", "CAPA"],
        ["checks", "target", "Effectiveness"],
        ["audit", "audit", "Audit log"],
    ];

    const links = {
        home: "index.html",
        notifications: "notifications/index.html",
        ncr: "ncr-details/index.html",
        containment: "containment/index.html",
        rca: "rca/index.html",
        capa: "capa/index.html",
        checks: "effectiveness/index.html",
        audit: "audit/index.html",
    };
    const sidebar = document.querySelector("aside");
    const active = sidebar.dataset.section;
    sidebar.innerHTML = `
<a href="/static/index.html" class="brand"><span>${icon("logo")}</span>NCR &amp; CAPA</a>
<button class="mobile-menu" aria-controls="navigation" aria-expanded="false" type="button">Menu <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button>
<nav id="navigation" class="nav" aria-label="Main"></nav>
<div class="foot"><strong>Quality management</strong><br>MFG-CP-04</div>
`;
    const menu = sidebar.querySelector("button");
    menu.onclick = () => menu.setAttribute("aria-expanded", menu.getAttribute("aria-expanded") === "false");
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
            menu.setAttribute("aria-expanded", "false");
            menu.focus();
        }
    });
    const nav = sidebar.querySelector("nav");
    nav.innerHTML = navItems
        .map(
            ([id, i, label]) =>
                `<a href="/static/${links[id]}" ${active === id ? 'aria-current="page"' : ""}>${icon(i)}${label}${id === "notifications" ? '<span class="pill" hidden></span>' : ""}</a>`,
        )
        .join("");
    const counter = nav.querySelector(".pill");
    function unread(n) {
        counter.textContent = n;
        counter.hidden = !n;
        counter.setAttribute("aria-label", n + " unread notifications");
    }
    async function get(path) {
        const response = await fetch("/api/v1/" + path, {
            cache: "no-store",
            signal: AbortSignal.timeout(15000),
        });
        if (!response.ok) throw new Error("Request failed");
        return response.json();
    }
    let recipient;
    function select(user) {
        recipient = user.user_id;
        try {
            localStorage.setItem("ncr-recipient", recipient);
        } catch {}
        unread(user.unread);
    }
    function directory() {
        return get("users").then((users) => {
            let last;
            try {
                last = localStorage.getItem("ncr-recipient");
            } catch {}
            const account =
                users.find((u) => u.user_id === last) ||
                users.find((u) => u.role === "quality_manager") ||
                users[0];
            if (account) select(account);
            return users;
        });
    }
    let users = directory();
    users.catch(() => {
        counter.hidden = true;
    });
    window.addEventListener("pageshow", (event) => {
        if (event.persisted) {
            users = directory();
            users.catch(() => {
                counter.hidden = true;
            });
        }
    });
    return {
        icon,
        get,
        select,
        unread,
        get recipient() {
            return recipient;
        },
        get users() {
            return users;
        },
    };
})();
