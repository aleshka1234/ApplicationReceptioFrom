const API_BASE = "";

function getToken() {
    return localStorage.getItem("admin_token");
}

function setToken(token) {
    if (token) {
        localStorage.setItem("admin_token", token);
    } else {
        localStorage.removeItem("admin_token");
    }
}

function updateUiAuthState() {
    const hasToken = !!getToken();
    document.getElementById("login-section").style.display = hasToken ? "none" : "block";
    document.getElementById("admin-section").style.display = hasToken ? "block" : "none";
}

async function login(event) {
    event.preventDefault();
    const messageEl = document.getElementById("login-message");
    messageEl.textContent = "";
    messageEl.className = "message";

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value.trim();

    try {
        const res = await fetch(`${API_BASE}/api/admin/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ username, password }),
        });

        if (!res.ok) {
            const data = await res.json().catch(() => ({}));
            messageEl.textContent = data.detail || "Ошибка авторизации";
            messageEl.className = "message error";
            return;
        }

        const data = await res.json();
        setToken(data.access_token);
        updateUiAuthState();
        await loadRequests();
    } catch (e) {
        messageEl.textContent = "Ошибка сети при авторизации";
        messageEl.className = "message error";
    }
}

async function loadRequests() {
    const token = getToken();
    if (!token) return;

    try {
        const res = await fetch(`${API_BASE}/api/admin/requests`, {
            headers: {
                Authorization: `Bearer ${token}`,
            },
        });

        if (res.status === 401) {
            setToken(null);
            updateUiAuthState();
            return;
        }

        if (!res.ok) {
            return;
        }

        const data = await res.json();
        const tbody = document.querySelector("#requests-table tbody");
        tbody.innerHTML = "";
        for (const r of data) {
            const tr = document.createElement("tr");
            const createdDate = new Date(r.created_at);
            tr.innerHTML = `
                <td>${r.id}</td>
                <td>${createdDate.toLocaleString()}</td>
                <td>${escapeHtml(r.full_name)}</td>
                <td>${escapeHtml(r.email)}</td>
                <td>${escapeHtml(r.phone || "")}</td>
                <td>${escapeHtml(r.comment || "")}</td>
            `;
            tbody.appendChild(tr);
        }
    } catch (e) {
        // тихо игнорируем для простоты
    }
}

async function exportRequests() {
    const token = getToken();
    if (!token) return;

    try {
        const res = await fetch(`${API_BASE}/api/admin/requests/export`, {
            headers: {
                Authorization: `Bearer ${token}`,
            },
        });

        if (res.status === 401) {
            setToken(null);
            updateUiAuthState();
            return;
        }

        if (!res.ok) {
            return;
        }

        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "requests.xlsx";
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
    } catch (e) {
        // тихо игнорируем для простоты
    }
}

function logout() {
    setToken(null);
    updateUiAuthState();
}

function escapeHtml(str) {
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

document.addEventListener("DOMContentLoaded", () => {
    document
        .getElementById("login-form")
        .addEventListener("submit", login);
    document
        .getElementById("refresh-requests")
        .addEventListener("click", loadRequests);
    document
        .getElementById("export-requests")
        .addEventListener("click", exportRequests);
    document
        .getElementById("logout")
        .addEventListener("click", logout);

    updateUiAuthState();
    if (getToken()) {
        loadRequests();
    }
});

