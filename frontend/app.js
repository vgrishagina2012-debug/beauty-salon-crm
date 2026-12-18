async function loadData() {
    const res = await fetch("/api/init-data");
    const data = await res.json();

    document.getElementById("revenue-value").textContent = `${data.revenue.toFixed(2)} ₽`;

    fillSelect("select-client", data.clients, c => `${c.full_name} (${c.phone})`, "Выберите клиента...");
    fillSelect("select-master", data.masters, m => `${m.full_name} — ${m.specialization}`, "Выберите мастера...");
    fillSelect("select-service", data.services, s => `${s.title} (${s.price} ₽)`, "Выберите услугу...");

    renderAppointments(data.appointments);
}

function fillSelect(elementId, items, labelFn, placeholder) {
    const select = document.getElementById(elementId);
    select.innerHTML = `<option value="">${placeholder}</option>`;
    items.forEach(item => {
        const opt = document.createElement("option");
        opt.value = item.id;
        opt.textContent = labelFn(item);
        select.appendChild(opt);
    });
}

function renderAppointments(appointments) {
    const tbody = document.getElementById("appointments-body");
    if (!appointments.length) {
        tbody.innerHTML = `<tr><td colspan="7" style="text-align:center;color:#6b7280;">Записей пока нет</td></tr>`;
        return;
    }

    tbody.innerHTML = appointments.map(a => `
        <tr>
            <td>${a.visit_datetime}</td>
            <td><strong>${a.client}</strong><br><small style="color:#6b7280">${a.phone}</small></td>
            <td>${a.master}</td>
            <td>${a.service}</td>
            <td>${a.price} ₽</td>
            <td>
                <span class="badge ${a.status === "Выполнен" ? "badge-done" : "badge-planned"}">
                    ${a.status}
                </span>
            </td>
            <td>
                ${a.status !== "Выполнен"
                    ? `<button class="btn-sm btn-outline-success" onclick="completeAppointment(${a.id})">Выполнено</button>`
                    : ""}
                <button class="btn-sm btn-outline-danger" onclick="deleteAppointment(${a.id})">Удалить</button>
            </td>
        </tr>
    `).join("");
}

document.getElementById("client-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const full_name = document.getElementById("client-name").value;
    const phone = document.getElementById("client-phone").value;

    const res = await fetch("/api/clients", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ full_name, phone })
    });

    if (res.ok) {
        e.target.reset();
        loadData();
    }
});

document.getElementById("appointment-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
        client_id: document.getElementById("select-client").value,
        master_id: document.getElementById("select-master").value,
        service_id: document.getElementById("select-service").value,
        visit_datetime: document.getElementById("visit-datetime").value
    };

    const res = await fetch("/api/appointments", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    });

    if (res.ok) {
        e.target.reset();
        loadData();
    }
});

async function completeAppointment(id) {
    await fetch(`/api/appointments/${id}/complete`, { method: "PATCH" });
    loadData();
}

async function deleteAppointment(id) {
    if (!confirm("Удалить запись?")) return;
    await fetch(`/api/appointments/${id}`, { method: "DELETE" });
    loadData();
}

loadData();