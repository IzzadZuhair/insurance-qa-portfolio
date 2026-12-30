// Tester tools: a learning panel at the bottom of the page. The portal works without this file.
//   Locators      point at an element and read its locator
//   API requests  every request the page sent, with its answer
//   Database      the rows in the tables (needs: python tools/run_app.py)
(() => {
  const calls = []; // the newest request first
  let tab = "locators";

  // Makes an element: make("p", "Hello")
  function make(tag, text, attributes = {}) {
    const element = document.createElement(tag);
    if (text !== undefined) element.textContent = text;
    for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, value);
    return element;
  }
  const pretty = (value) => (value === undefined || value === null ? "(empty)" : JSON.stringify(value, null, 2));

  // ---------- the panel ----------
  const toggle = make("button", "Tester tools", { type: "button", id: "tools-toggle", "data-testid": "tools-toggle" });
  const panel = make("section", undefined, { id: "tools", "aria-label": "Tester tools" });
  const head = make("div", undefined, { class: "tools-head" });
  const content = make("div");
  panel.append(head, content);
  panel.hidden = true;
  document.querySelector(".topbar").append(toggle);
  document.body.append(panel);

  const tabs = { locators: "Locators", requests: "API requests", database: "Database" };
  for (const [name, label] of Object.entries(tabs)) {
    const button = make("button", label, { type: "button", id: `tools-${name}` });
    button.addEventListener("click", () => { tab = name; draw(); });
    head.append(button);
  }
  const close = make("button", "Close tools", { type: "button", class: "push" });
  head.append(close);

  function setOpen(open) {
    // While a claim is open, only things inside its dialog can be clicked. So the panel moves in.
    const dialog = document.querySelector("dialog[open]");
    (dialog || document.querySelector(".topbar")).append(toggle);
    (dialog || document.body).append(panel);
    panel.hidden = !open;
    toggle.hidden = open;
    document.body.classList.toggle("tools-open", open);
    draw();
  }
  toggle.addEventListener("click", () => setOpen(true));
  close.addEventListener("click", () => setOpen(false));
  const claimDialog = document.getElementById("claim-dialog");
  new MutationObserver(() => setOpen(!panel.hidden))
    .observe(claimDialog, { attributes: true, attributeFilter: ["open"] });

  function draw() {
    const open = !panel.hidden;
    document.body.classList.toggle("show-locators", open && tab === "locators");
    for (const name of Object.keys(tabs)) {
      document.getElementById(`tools-${name}`).setAttribute("aria-pressed", String(name === tab));
    }
    if (!open) return;
    content.innerHTML = "";
    if (tab === "locators") drawLocators();
    if (tab === "requests") drawRequests();
    if (tab === "database") drawDatabase();
  }

  // ---------- locators ----------
  function drawLocators() {
    content.append(
      make("p", "Point at anything with a dashed line. To check a locator yourself, press F12, open Console and paste the last line."),
      make("pre", "Nothing selected yet", { id: "tools-locator" }),
    );
  }

  document.addEventListener("mouseover", (event) => {
    if (panel.hidden || tab !== "locators" || panel.contains(event.target)) return;
    const element = event.target.closest("[data-testid]");
    if (!element) return;
    document.querySelector(".picked")?.classList.remove("picked");
    element.classList.add("picked");
    const id = element.dataset.testid;
    const css = `[data-testid="${id}"]`;
    document.getElementById("tools-locator").textContent = [
      `Element     <${element.tagName.toLowerCase()}>`,
      `Test ID     ${id}`,
      `Playwright  page.get_by_test_id("${id}")`,
      `CSS         ${css}`,
      `Matches     ${document.querySelectorAll(css).length} (a good locator matches exactly 1)`,
      `Console     document.querySelectorAll('${css}')`,
    ].join("\n");
  });

  // ---------- API requests ----------
  window.addEventListener("api-call", (event) => {
    calls.unshift(event.detail);
    calls.length = Math.min(calls.length, 30);
    if (!panel.hidden && tab !== "locators") draw(); // a request may have changed the database too
  });

  function drawRequests() {
    content.append(make("p", "Newest first. The same requests are in DevTools: press F12, open Network and choose Fetch/XHR."));
    if (!calls.length) content.append(make("p", "No requests yet. Log in to send the first one."));
    for (const call of calls) {
      const box = make("details");
      box.append(
        make("summary", `${call.status || "failed"}  ${call.method} ${call.path}`),
        make("strong", "Request headers"), make("pre", pretty(call.headers)),
        make("strong", "Request body"), make("pre", pretty(call.sent && JSON.parse(call.sent))),
        make("strong", "Response body"), make("pre", pretty(call.body)),
      );
      content.append(box);
    }
  }

  // ---------- database ----------
  let table = "claims";
  let drawing = 0; // if a newer drawing has started, an older answer is thrown away

  async function drawDatabase() {
    drawing += 1;
    const mine = drawing;
    const answer = await fetch("/dev/tables");
    if (!answer.ok) {
      if (mine !== drawing || tab !== "database") return;
      content.replaceChildren(
        make("p", "The database view is switched off. Stop the server and start it with:"),
        make("pre", "python tools/run_app.py"),
      );
      return;
    }
    const names = await answer.json();
    const data = await (await fetch(`/dev/tables/${table}`)).json();
    if (mine !== drawing || tab !== "database") return;

    const select = make("select", undefined, { id: "tools-table", "aria-label": "Table" });
    for (const name of names) select.append(make("option", name));
    select.value = table;
    select.addEventListener("change", () => { table = select.value; drawDatabase(); });

    const grid = make("table");
    const header = make("tr");
    for (const column of data.columns) header.append(make("th", column));
    grid.append(header);
    for (const row of data.rows) {
      const line = make("tr");
      for (const column of data.columns) line.append(make("td", row[column] === null ? "NULL" : String(row[column])));
      grid.append(line);
    }
    const scroll = make("div", undefined, { class: "table-scroll" });
    scroll.append(grid);
    content.replaceChildren(
      select,
      make("pre", data.sql),
      scroll,
      make("p", data.rows.length ? "The browser cannot read a database. The server ran this SQL and sent the rows." : "This table is empty."),
    );
  }
})();
