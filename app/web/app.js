// The claims portal. Plain JavaScript: no framework and no build step.
//
// Every feature works the same way, so once you can read one, you can read all of them:
//   1. the user clicks or submits
//   2. api(...) sends a request to the server
//   3. the answer is written into the page
(() => {
  const $ = (id) => document.getElementById(id);
  const PAGE_SIZE = 10;
  let token = null;
  let role = null;
  let page = 1; // which page of the claims table is showing
  let lastLoad = 0; // counts the times the claims table was loaded
  let openClaimId = null; // which claim is open in the dialog
  let quote = null; // the last quote, used by "Buy this policy"
  // One key per claim attempt: a double click or a retry reuses it, so the server creates one claim.
  let claimKey = crypto.randomUUID();

  // ---------- helpers ----------
  async function api(path, options = {}) {
    const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
    if (token) headers.Authorization = `Bearer ${token}`;
    const method = options.method || "GET";
    let result = { ok: false, status: 0, body: { detail: "Cannot reach the server" }, total: 0 };
    try {
      const response = await fetch(path, { ...options, headers });
      let body = null;
      try { body = await response.json(); } catch (_) { /* no body, for example 204 */ }
      const total = Number(response.headers.get("X-Total-Count"));
      result = { ok: response.ok, status: response.status, body, total };
    } catch (_) { /* the server is not running */ }
    // Tell the tester tools panel about this request (see tester-tools.js).
    const call = { method, path, headers, sent: options.body, status: result.status, body: result.body };
    window.dispatchEvent(new CustomEvent("api-call", { detail: call }));
    return result;
  }

  function errorText(body) {
    if (!body) return "Something went wrong";
    if (typeof body.detail === "string") return body.detail;
    return "Please check the values you entered";
  }

  function showMessage(id, text, kind) {
    $(id).textContent = text;
    $(id).className = kind || "";
  }

  const isWholeNumber = (text) => /^[0-9]+$/.test(text) && Number(text) > 0;

  // "2026-01-31T09:30:00.12" becomes "2026-01-31 09:30 UTC"
  const niceTime = (iso) => `${iso.slice(0, 16).replace("T", " ")} UTC`;

  // Adds <li>text<small>details</small></li>. textContent shows user text as text, never as HTML.
  // That is what stops a note such as <script>...</script> from running.
  function addLine(list, text, details) {
    const line = document.createElement("li");
    const small = document.createElement("small");
    line.textContent = text;
    small.textContent = details;
    line.appendChild(small);
    list.appendChild(line);
  }

  // ---------- login and logout ----------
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
    $("user-bar").hidden = false;
    $("main").hidden = false;
    $("claim-form").hidden = role !== "customer";
    $("quote-form").hidden = role !== "customer";
    await loadPolicies();
    await loadClaims();
  });

  $("logout").addEventListener("click", async () => {
    await api("/auth/logout", { method: "POST" }); // the server forgets the token too
    token = null;
    role = null;
    page = 1;
    claimKey = crypto.randomUUID();
    // Clear everything, so the next user does not see the last user's work.
    for (const id of ["login-form", "claim-form", "filter-form", "quote-form"]) $(id).reset();
    showMessage("message", "");
    showMessage("quote-message", "");
    $("quote-result").hidden = true;
    $("claims").innerHTML = "";
    $("policies").innerHTML = "";
    showPage("claims");
    $("main").hidden = true;
    $("user-bar").hidden = true;
    $("login-form").hidden = false;
  });

  // ---------- tabs ----------
  function showPage(name) {
    for (const each of ["claims", "policies"]) {
      $(`${each}-page`).hidden = each !== name;
      if (each === name) $(`tab-${each}`).setAttribute("aria-current", "page");
      else $(`tab-${each}`).removeAttribute("aria-current");
    }
  }
  $("tab-claims").addEventListener("click", () => showPage("claims"));
  $("tab-policies").addEventListener("click", () => showPage("policies"));

  // ---------- policies ----------
  async function loadPolicies() {
    const result = await api("/policies");
    if (!result.ok) return;
    const select = $("policy");
    select.innerHTML = "";
    $("policies").innerHTML = "";
    for (const p of result.body) {
      const option = document.createElement("option");
      option.value = p.id;
      option.textContent = `#${p.id} ${p.product} (limit ${p.coverage_limit}, ${p.status})`;
      select.appendChild(option);

      const line = document.createElement("li");
      line.dataset.testid = `policy-${p.id}`;
      line.innerHTML = `<strong>#${p.id} ${p.product}</strong><span>Coverage RM ${p.coverage_limit}</span>` +
        `<span>RM ${p.annual_premium} a year</span><span class="badge ${p.status}">${p.status}</span>`;
      $("policies").appendChild(line);
    }
  }

  function hideQuote() {
    quote = null;
    $("quote-result").hidden = true;
  }
  // A changed form makes the old price wrong, so the price must disappear.
  $("quote-form").addEventListener("input", hideQuote);

  $("quote-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    hideQuote();
    showMessage("quote-message", "");
    const age = $("age").value.trim();
    const coverage = $("coverage").value.trim();
    if (!isWholeNumber(age) || !isWholeNumber(coverage)) {
      showMessage("quote-message", "Age and coverage must be whole numbers", "error");
      return;
    }
    const wanted = { product: $("product").value, age: Number(age), coverage_limit: Number(coverage) };
    const result = await api("/quotes", { method: "POST", body: JSON.stringify(wanted) });
    if (!result.ok) {
      showMessage("quote-message", errorText(result.body), "error");
      return;
    }
    quote = wanted;
    $("premium").textContent = result.body.annual_premium;
    $("quote-result").hidden = false;
  });

  $("buy-policy").addEventListener("click", async () => {
    if (!quote) return;
    $("buy-policy").disabled = true; // a second click must not buy a second policy
    const result = await api("/policies", { method: "POST", body: JSON.stringify(quote) });
    $("buy-policy").disabled = false;
    if (!result.ok) {
      showMessage("quote-message", errorText(result.body), "error");
      return;
    }
    hideQuote();
    showMessage("quote-message", `Policy #${result.body.id} bought`, "ok");
    await loadPolicies();
  });

  // ---------- totals ----------
  async function loadDashboard() {
    const result = await api("/dashboard");
    if (!result.ok) return;
    $("total-claims").textContent = result.body.total_claims;
    $("pending-claims").textContent = result.body.pending_claims;
    $("approved-amount").textContent = result.body.approved_amount;
    $("paid-amount").textContent = result.body.paid_amount;
  }

  // ---------- claims table ----------
  async function loadClaims() {
    lastLoad += 1;
    const thisLoad = lastLoad;
    const filters = new URLSearchParams({
      search: $("search").value, sort: $("sort").value, page, page_size: PAGE_SIZE,
    });
    if ($("status-filter").value) filters.set("status", $("status-filter").value);
    const result = await api(`/claims?${filters}`);
    // If a newer load has started, this answer is old. Showing it would hide the user's last search.
    if (!result.ok || thisLoad !== lastLoad) return;
    const pages = Math.max(1, Math.ceil(result.total / PAGE_SIZE));
    if (page > pages) { // for example: the only claim on the last page was approved and filtered out
      page = pages;
      return loadClaims();
    }
    const body = $("claims");
    body.innerHTML = "";
    for (const c of result.body) {
      const row = document.createElement("tr");
      row.dataset.testid = `claim-row-${c.id}`;
      row.innerHTML = `<td><a href="#claim-${c.id}" data-testid="open-claim-${c.id}">${c.id}</a></td>` +
        `<td>${c.policy_id}</td><td class="number">${c.amount}</td><td class="reason"></td>` +
        `<td data-testid="status-${c.id}"><span class="badge ${c.status}">${c.status}</span></td><td class="actions"></td>`;
      row.querySelector(".reason").textContent = c.reason; // textContent avoids HTML injection
      row.querySelector("a").addEventListener("click", (event) => {
        event.preventDefault();
        openClaim(c.id);
      });
      if (role === "adjuster" && c.status === "PENDING") {
        for (const action of ["approve", "reject"]) {
          const button = document.createElement("button");
          button.type = "button";
          button.className = action === "approve" ? "" : "secondary";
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
    $("no-claims").hidden = result.body.length > 0;
    $("page-info").textContent = `Page ${page} of ${pages} (${result.total} claims)`;
    $("previous-page").disabled = page <= 1;
    $("next-page").disabled = page >= pages;
    await loadDashboard();
  }

  $("filter-form").addEventListener("submit", (event) => {
    event.preventDefault();
    page = 1; // new filters start at the first page
    loadClaims();
  });
  $("previous-page").addEventListener("click", () => { page -= 1; loadClaims(); });
  $("next-page").addEventListener("click", () => { page += 1; loadClaims(); });

  // ---------- submitting a claim ----------
  $("claim-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    showMessage("message", "");
    const amountText = $("amount").value.trim();
    if (!isWholeNumber(amountText)) {
      showMessage("message", "Amount must be a whole number greater than 0", "error");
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
      showMessage("message", `Claim #${result.body.id} submitted`, "ok");
      $("amount").value = "";
      $("reason").value = "";
      claimKey = crypto.randomUUID();
      // Show the first page without filters, otherwise the new claim could be out of sight.
      $("filter-form").reset();
      page = 1;
      await loadClaims();
    } else {
      showMessage("message", errorText(result.body), "error");
    }
  });

  // ---------- one claim: history, notes and payment ----------
  async function openClaim(id) {
    openClaimId = id;
    showMessage("claim-message", "");
    $("note-form").reset();
    if (await loadClaim()) $("claim-dialog").showModal();
  }

  async function loadClaim() {
    const url = `/claims/${openClaimId}`;
    const [claim, history, notes] = await Promise.all([
      api(url), api(`${url}/history`), api(`${url}/notes`),
    ]);
    if (!claim.ok || !history.ok || !notes.ok) return false;

    const c = claim.body;
    $("claim-title").textContent = `Claim #${c.id}`;
    $("claim-summary").textContent = `RM ${c.amount} on policy #${c.policy_id}. ${c.status}. ${c.reason}`;
    const paid = history.body.some((line) => line.event === "PAID");
    $("pay-claim").hidden = !(role === "adjuster" && c.status === "APPROVED" && !paid);

    $("history").innerHTML = "";
    for (const line of history.body) addLine($("history"), line.event, `${line.by}, ${niceTime(line.at)}`);
    $("notes").innerHTML = "";
    for (const note of notes.body) addLine($("notes"), note.text, `${note.by}, ${niceTime(note.at)}`);
    return true;
  }

  $("close-claim").addEventListener("click", () => $("claim-dialog").close());

  $("note-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    $("add-note").disabled = true;
    const result = await api(`/claims/${openClaimId}/notes`, {
      method: "POST",
      body: JSON.stringify({ text: $("note-text").value }),
    });
    $("add-note").disabled = false;
    if (!result.ok) {
      showMessage("claim-message", errorText(result.body), "error");
      return;
    }
    showMessage("claim-message", "Note added", "ok");
    $("note-form").reset();
    await loadClaim();
  });

  $("pay-claim").addEventListener("click", async () => {
    $("pay-claim").disabled = true;
    const result = await api(`/claims/${openClaimId}/payment`, { method: "POST" });
    $("pay-claim").disabled = false;
    if (result.ok) showMessage("claim-message", `RM ${result.body.amount} paid`, "ok");
    else showMessage("claim-message", errorText(result.body), "error");
    await loadClaim();
    await loadDashboard();
  });
})();
