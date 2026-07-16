const API = "";

async function api(path, options = {}) {
  const res = await fetch(`${API}/api${path}`, options);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

async function loadSchema() {
  const data = await api("/schema");
  const tree = document.getElementById("schemaTree");
  tree.innerHTML = "";
  for (const [name, info] of Object.entries(data.schema)) {
    const details = document.createElement("details");
    details.className = "mb-1";
    const summary = document.createElement("summary");
    summary.className = "cursor-pointer font-medium py-0.5 hover:text-blue-600";
    summary.textContent = `${name} (${info.row_count} rows)`;
    details.appendChild(summary);

    const colList = document.createElement("div");
    colList.className = "pl-3 space-y-0.5 text-gray-500";
    info.columns.forEach(col => {
      const colDiv = document.createElement("div");
      colDiv.textContent = `${col.name} ${col.type}${col.primary_key ? " PK" : ""}`;
      colList.appendChild(colDiv);
    });
    info.foreign_keys.forEach(fk => {
      const fkDiv = document.createElement("div");
      fkDiv.className = "text-blue-500 text-[10px]";
      fkDiv.textContent = `FK: ${fk.column} → ${fk.references}(${fk.ref_column})`;
      colList.appendChild(fkDiv);
    });
    details.appendChild(colList);
    tree.appendChild(details);
  }
}

async function seedData() {
  document.getElementById("seedBtn").textContent = "Seeding...";
  try {
    const result = await api("/seed", { method: "POST" });
    document.getElementById("seedBtn").textContent = "✓ Seeded";
    await loadSchema();
    addMessage("system", `Database seeded: ${result.tables.join(", ")}`);
  } catch (err) {
    document.getElementById("seedBtn").textContent = "Seed Data";
    addMessage("error", `Seed failed: ${err.message}`);
  }
}

document.getElementById("seedBtn").addEventListener("click", seedData);
document.getElementById("clearBtn").addEventListener("click", async () => {
  await api("/history", { method: "DELETE" });
  document.getElementById("messages").innerHTML = "";
});

document.getElementById("chatForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("questionInput");
  const question = input.value.trim();
  if (!question) return;
  input.value = "";

  addMessage("user", question);
  const loadingId = addMessage("assistant", "Thinking...");

  try {
    const result = await api("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    document.getElementById(loadingId)?.remove();

    if (result.error) {
      addMessage("error", `⚠ ${result.error}`);
      return;
    }
    renderResponse(result);
  } catch (err) {
    document.getElementById(loadingId)?.remove();
    addMessage("error", `Error: ${err.message}`);
  }
});

function addMessage(role, content) {
  const messages = document.getElementById("messages");
  const id = `msg-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
  const div = document.createElement("div");
  div.id = id;
  div.className = `chat-message ${role === "user" ? "text-right" : role === "error" ? "text-center" : ""}`;
  div.innerHTML = `<div class="inline-block max-w-xl text-left p-3 rounded-lg ${
    role === "user" ? "bg-blue-600 text-white" :
    role === "error" ? "bg-red-50 text-red-600 border border-red-200" :
    role === "system" ? "bg-gray-100 text-gray-600 text-sm" :
    "bg-white border shadow-sm"
  }">${escapeHtml(content)}</div>`;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return id;
}

function renderResponse(result) {
  const messages = document.getElementById("messages");
  const id = `msg-${Date.now()}`;
  const div = document.createElement("div");
  div.id = id;
  div.className = "chat-message";
  div.innerHTML = `<div class="inline-block max-w-xl text-left bg-white border shadow-sm rounded-lg p-4 w-full">
    <div class="flex items-center gap-2 mb-2">
      <span class="text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full">Read-Only Safe</span>
    </div>
    <p class="text-gray-800">${escapeHtml(result.answer)}</p>
    <div id="chart-${id}" class="mt-3" style="max-height: 250px"></div>
    ${result.rows && result.rows.length ? renderTable(result.columns, result.rows) : ""}
    <details class="mt-2">
      <summary class="text-xs text-gray-400 cursor-pointer hover:text-gray-600">SQL</summary>
      <pre class="text-xs bg-gray-50 p-2 rounded mt-1 overflow-x-auto">${escapeHtml(result.sql)}</pre>
    </details>
  </div>`;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;

  if (result.chart) {
    setTimeout(() => renderChart(`chart-${id}`, result.chart), 50);
  }
}

function renderTable(columns, rows) {
  let html = '<div class="overflow-x-auto mt-2"><table class="text-xs w-full border-collapse">';
  html += "<thead><tr class='bg-gray-50'>";
  columns.forEach(c => { html += `<th class='border px-2 py-1 text-left font-medium'>${escapeHtml(c)}</th>`; });
  html += "</tr></thead><tbody>";
  rows.slice(0, 20).forEach(row => {
    html += "<tr class='hover:bg-gray-50'>";
    row.forEach(cell => { html += `<td class='border px-2 py-1'>${escapeHtml(cell ?? "NULL")}</td>`; });
    html += "</tr>";
  });
  html += "</tbody></table></div>";
  return html;
}

function renderChart(elementId, chartData) {
  const canvas = document.createElement("canvas");
  document.getElementById(elementId).appendChild(canvas);
  new Chart(canvas, {
    type: chartData.type || "bar",
    data: { labels: chartData.labels, datasets: chartData.datasets },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
    },
  });
}

function escapeHtml(text) {
  if (typeof text !== "string") return String(text);
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

async function loadHistory() {
  try {
    const data = await api("/history");
    data.history.forEach(h => {
      addMessage("user", h.question);
      if (h.safe && h.sql) {
        renderResponse(h);
      } else {
        addMessage("error", `Blocked: ${h.answer}`);
      }
    });
  } catch (e) { /* first load, no history yet */ }
}

loadSchema();
loadHistory();
