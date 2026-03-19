const API_BASE = "";

let currentCaptchaId = null;

async function loadCaptcha() {
    try {
        const res = await fetch(`${API_BASE}/api/captcha`);
        if (!res.ok) {
            throw new Error("Ошибка загрузки капчи");
        }
        const data = await res.json();
        currentCaptchaId = data.id;
        document.getElementById("captcha-question").textContent = data.question;
        document.getElementById("captcha-answer").value = "";
    } catch (e) {
        const el = document.getElementById("form-message");
        el.textContent = "Не удалось загрузить капчу. Попробуйте обновить страницу.";
        el.className = "message error";
    }
}

async function submitForm(event) {
    event.preventDefault();
    const messageEl = document.getElementById("form-message");
    messageEl.textContent = "";
    messageEl.className = "message";

    const full_name = document.getElementById("full_name").value.trim();
    const email = document.getElementById("email").value.trim();
    const phone = document.getElementById("phone").value.trim();
    const comment = document.getElementById("comment").value.trim();
    const captcha_answer = document.getElementById("captcha-answer").value.trim();

    if (!currentCaptchaId) {
        messageEl.textContent = "Капча не загружена. Обновите страницу.";
        messageEl.className = "message error";
        return;
    }

    const payload = {
        full_name,
        email,
        phone: phone || null,
        comment: comment || null,
        captcha_id: currentCaptchaId,
        captcha_answer,
    };

    try {
        const res = await fetch(`${API_BASE}/api/requests`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        });

        if (!res.ok) {
            const data = await res.json().catch(() => ({}));
            const detail = data.detail || "Ошибка отправки заявки";
            messageEl.textContent = detail;
            messageEl.className = "message error";
            await loadCaptcha();
            return;
        }

        messageEl.textContent = "Заявка успешно отправлена!";
        messageEl.className = "message success";
        document.getElementById("request-form").reset();
        await loadCaptcha();
    } catch (e) {
        messageEl.textContent = "Ошибка сети при отправке заявки";
        messageEl.className = "message error";
    }
}

document.addEventListener("DOMContentLoaded", () => {
    document
        .getElementById("request-form")
        .addEventListener("submit", submitForm);
    document
        .getElementById("captcha-refresh")
        .addEventListener("click", loadCaptcha);

    loadCaptcha();
});

