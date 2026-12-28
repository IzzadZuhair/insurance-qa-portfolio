(() => {
  const $ = (id) => document.getElementById(id);
  let token = null;
  let role = null;
  // One key per claim attempt: a double click or a retry reuses it, so the server creates one claim.
  let claimKey = crypto.randomUUID();

  async function api(path, options = {}) {
    const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
    if (token) headers.Authorization = `Bearer ${token}`;
    const response = await fetch(path, { ...options, headers });
    let body = null;
    try { body = await response.json(); } catch (_) { /* no body */ }
    return { ok: response.ok, status: response.status, body };
  }

  function errorText(body) {
    if (!body) return "Something went wrong";
    if (typeof body.detail === "string") return body.detail;
    return "Please check the values you entered";
  }

  $("login-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    $("login-error").textContent = "";
    const result = await api("/auth/login", {
      method: "POST",
      body: JSON.stringify({ username: $("username").value, password: $("password").value }),
    });
    if (!result.ok) {
      $("login-error").textContent = errorText(result.body);
      return;
    }
    token = result.body.token;
    role = result.body.role;
    $("welcome").textContent = `Signed in as ${result.body.username} (${role})`;
    $("login-form").hidden = true;
    $("main").hidden = false;
    $("claim-form").hidden = role !== "customer";
    await loadPolicies();
    await loadClaims();
  });

  $("logout").addEventListener("click", () => {
    token = null;
    role = null;
    $("main").hidden = true;
    $("login-form").hidden = false;
    $("password").value = "";
  });

  async function loadPolicies() {
    const result = await api("/policies");
    const select = $("policy");
    select.innerHTML = "";
    if (!result.ok) return;
    for (const p of result.body) {
      const option = document.createElement("option");
      option.value = p.id;
      option.textContent = `#${p.id} ${p.product} (limit ${p.coverage_limit}, ${p.status})`;
      select.appendChild(option);
    }
  }

  async function loadClaims() {
    const result = await api("/claims");
    const body = $("claims");
    body.innerHTML = "";
    if (!result.ok) return;
    for (const c of result.body) {
      const row = document.createElement("tr");
      row.dataset.testid = `claim-row-${c.id}`;
      row.innerHTML = `<td>${c.id}</td><td>${c.policy_id}</td><td>${c.amount}</td>` +
        `<td class="reason"></td><td class="status" data-testid="status-${c.id}">${c.status}</td><td class="actions"></td>`;
      row.querySelector(".reason").textContent = c.reason; // textContent avoids HTML injection
      if (role === "adjuster" && c.status === "PENDING") {
        for (const action of ["approve", "reject"]) {
          const button = document.createElement("button");
          button.type = "button";
          button.textContent = action[0].toUpperCase() + action.slice(1);
          button.dataset.testid = `${action}-${c.id}`;
          button.addEventListener("click", async () => {
            const res = await api(`/claims/${c.id}/${action}`, { method: "POST" });
            if (!res.ok) $("message").textContent = errorText(res.body);
            await loadClaims();
          });
          row.querySelector(".actions").appendChild(button);
        }
      }
      body.appendChild(row);
    }
  }

  $("claim-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = $("message");
    message.className = "";
    message.textContent = "";
    const amountText = $("amount").value.trim();
    if (!/^[0-9]+$/.test(amountText) || Number(amountText) <= 0) {
      message.className = "error";
      message.textContent = "Amount must be a whole number greater than 0";
      return;
    }
    $("submit-claim").disabled = true;
    const result = await api("/claims", {
      method: "POST",
      headers: { "Idempotency-Key": claimKey },
      body: JSON.stringify({
        policy_id: Number($("policy").value),
        amount: Number(amountText),
        reason: $("reason").value,
      }),
    });
    $("submit-claim").disabled = false;
    if (result.ok) {
      message.className = "ok";
      message.textContent = `Claim #${result.body.id} submitted`;
      $("amount").value = "";
      $("reason").value = "";
      claimKey = crypto.randomUUID();
      await loadClaims();
    } else {
      message.className = "error";
      message.textContent = errorText(result.body);
    }
  });
})();
