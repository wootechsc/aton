// ---- DADOS PERSISTIDOS EM LOCALSTORAGE ----
const DEFAULT_AGENTS = [
  { id: "aton", name: "ATON", role: "Orquestração e automação", prompt: "Você é o ATON, superagente orquestrador em PT-BR." },
  { id: "devops", name: "DevOps", role: "Infraestrutura e deploy", prompt: "Você é especialista em DevOps, Docker, CI/CD e diagnóstico de servidores." },
  { id: "qa", name: "QA", role: "Testes e validação", prompt: "Você é especialista em QA independente, testes automatizados e verificação de evidências." },
];

const DEFAULT_TEAMS = [
  { id: "team-sw", name: "Equipe de Software", goal: "Planejar, executar e validar entregas de software.", members: ["aton", "devops", "qa"] },
];

const QUEUE_ITEMS = [
  { icon: "🗄", name: "Integração ERP", desc: "Sincronização de dados", pct: 76, status: "ok", label: "Conectado" },
  { icon: "⚙", name: "Processamento de Pedidos", desc: "Execução em lote", pct: 42, status: "ok", label: "Conectado" },
  { icon: "📄", name: "Geração de Relatórios", desc: "Relatórios operacionais", pct: 100, status: "done", label: "Concluído" },
  { icon: "☁", name: "Envio de Dados (API)", desc: "Integração com parceiros", pct: 58, status: "ok", label: "Conectado" },
  { icon: "↻", name: "Atualização de Cadastros", desc: "Base de clientes e produtos", pct: 23, status: "stop", label: "Interrompido" },
];

let agents = JSON.parse(localStorage.getItem("aton_agents") || "null") || DEFAULT_AGENTS;
let teams = JSON.parse(localStorage.getItem("aton_teams") || "null") || DEFAULT_TEAMS;
let productionStopped = false;

function saveState() {
  localStorage.setItem("aton_agents", JSON.stringify(agents));
  localStorage.setItem("aton_teams", JSON.stringify(teams));
}

// ---- NAVEGAÇÃO ----
document.querySelectorAll("[data-view]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const view = btn.getAttribute("data-view");
    document.querySelectorAll("main section").forEach((s) => s.classList.add("hidden"));
    document.getElementById(`view-${view}`).classList.remove("hidden");
    document.querySelectorAll("[data-view]").forEach((b) => b.classList.toggle("active", b.getAttribute("data-view") === view));
  });
});

// ---- FILA DE PRODUÇÃO ----
function renderQueue() {
  const el = document.getElementById("queue-list");
  if (!el) return;
  el.innerHTML = QUEUE_ITEMS.map((item) => `
    <div class="queue-row">
      <div class="q-icon">${item.icon}</div>
      <div><div class="q-name">${item.name}</div><div class="q-desc">${item.desc}</div></div>
      <div class="progress-track"><div class="progress-fill" style="width:${item.pct}%"></div></div>
      <div class="q-pct">${item.pct}%</div>
      <div class="pill ${item.status}">● ${item.label}</div>
    </div>
  `).join("");
}

document.getElementById("start-prod-btn").addEventListener("click", () => {
  productionStopped = false;
  document.getElementById("prod-status-label").textContent = "● Sistemas operacionais";
  document.getElementById("prod-status-label").style.color = "#4ade80";
  addLog("[INFO] Produção iniciada.", "info");
});
document.getElementById("stop-prod-btn").addEventListener("click", () => {
  productionStopped = true;
  document.getElementById("prod-status-label").textContent = "● Produção interrompida";
  document.getElementById("prod-status-label").style.color = "#fca5a5";
  addLog("[EXEC] Produção parada manualmente.", "exec");
});

// ---- LOGS & CHAT ----
function addLog(text, type = "info") {
  const term = document.getElementById("exec-logs");
  if (!term) return;
  const time = new Date().toTimeString().slice(0, 8);
  const line = document.createElement("div");
  line.innerHTML = `[${time}] <span class="${type}">${text}</span>`;
  term.appendChild(line);
  term.scrollTop = term.scrollHeight;
}

function addChatBubble(who, text, isAton = false) {
  const box = document.getElementById("chat-box");
  if (!box) return;
  const time = new Date().toTimeString().slice(0, 5);
  const div = document.createElement("div");
  div.className = `msg ${isAton ? "aton" : "user"}`;
  div.innerHTML = `<div class="msg-meta"><strong>${who}</strong> · ${time}</div><div class="msg-bubble">${text.replace(/</g, "&lt;")}</div>`;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

document.getElementById("interrupt-btn").addEventListener("click", () => {
  addLog("[EXEC] Execução interrompida pelo usuário.", "exec");
  document.getElementById("exec-subtitle").textContent = "Execução interrompida";
});

// ---- AGENTES & EQUIPES ----
function renderAgentsAndTeams() {
  const agentsGrid = document.getElementById("agents-grid");
  const teamsGrid = document.getElementById("teams-grid");
  const connected = document.getElementById("connected-agents-list");
  const selectMembers = document.getElementById("team-members");
  const delegateSelect = document.getElementById("delegate-target");

  agentsGrid.innerHTML = agents.map((a) => `
    <div class="agent-card"><h4>🤖 ${a.name}</h4><p><strong>${a.role}</strong></p><p>${a.prompt}</p></div>
  `).join("");

  teamsGrid.innerHTML = teams.map((t) => {
    const names = t.members.map((id) => agents.find((a) => a.id === id)?.name || id).join(", ");
    return `<div class="agent-card"><h4>👥 ${t.name}</h4><p>${t.goal}</p><p style="margin-top:6px;"><strong>Membros:</strong> ${names}</p></div>`;
  }).join("");

  connected.innerHTML = agents.map((a) => `
    <div style="display:flex; justify-content:space-between; align-items:center; padding:6px 8px; background:var(--card-2); border-radius:8px;">
      <span><span style="color:#4ade80;">●</span> <strong>${a.name}</strong></span>
      <span style="color:var(--muted); font-size:0.74rem;">${a.role}</span>
    </div>
  `).join("");

  selectMembers.innerHTML = agents.map((a) => `<option value="${a.id}">${a.name} (${a.role})</option>`).join("");

  delegateSelect.innerHTML =
    `<optgroup label="Equipes">` +
    teams.map((t) => `<option value="team:${t.id}">👥 ${t.name}</option>`).join("") +
    `</optgroup><optgroup label="Agentes">` +
    agents.map((a) => `<option value="agent:${a.id}">🤖 ${a.name}</option>`).join("") +
    `</optgroup>`;
}

document.getElementById("create-agent-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const name = document.getElementById("agent-name").value.trim();
  const role = document.getElementById("agent-role").value.trim();
  const prompt = document.getElementById("agent-prompt").value.trim();
  if (!name || !role || !prompt) return;
  agents.push({ id: `ag-${Date.now()}`, name, role, prompt });
  saveState();
  renderAgentsAndTeams();
  e.target.reset();
  addLog(`[INFO] Novo agente criado: ${name} (${role})`, "info");
});

document.getElementById("create-team-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const name = document.getElementById("team-name").value.trim();
  const goal = document.getElementById("team-goal").value.trim();
  const members = Array.from(document.getElementById("team-members").selectedOptions).map((o) => o.value);
  if (!name || !goal || members.length === 0) return;
  teams.push({ id: `tm-${Date.now()}`, name, goal, members });
  saveState();
  renderAgentsAndTeams();
  e.target.reset();
  addLog(`[INFO] Nova equipe criada: ${name} (${members.length} agentes)`, "info");
});

// ---- ENVIO / DELEGAÇÃO VIA FREELLM (PROXY LOCAL) ----
document.getElementById("command-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("command-input");
  const text = input.value.trim();
  if (!text) return;
  if (productionStopped) {
    addLog("[EXEC] Bloqueado: produção parada.", "exec");
    return;
  }

  const apiKey = localStorage.getItem("aton_freellm_api_key") || "";
  const baseUrl = (localStorage.getItem("aton_freellm_base_url") || "https://free.wootech.com.br/v1").replace(/\/+$/, "");
  if (!apiKey) {
    addChatBubble("ATON", "Cadastre sua chave FreeLLM na aba Configurações antes de delegar tarefas.", true);
    return;
  }

  const targetVal = document.getElementById("delegate-target").value;
  let targetLabel = "ATON";
  let systemPrompt = "Você é o ATON, assistente e orquestrador em PT-BR.";

  if (targetVal.startsWith("agent:")) {
    const ag = agents.find((a) => a.id === targetVal.slice(6));
    if (ag) {
      targetLabel = ag.name;
      systemPrompt = `Você é o agente ${ag.name} (${ag.role}). ${ag.prompt}`;
    }
  } else if (targetVal.startsWith("team:")) {
    const tm = teams.find((t) => t.id === targetVal.slice(5));
    if (tm) {
      const membersDesc = tm.members.map((id) => {
        const ag = agents.find((a) => a.id === id);
        return ag ? `${ag.name} (${ag.role})` : id;
      }).join(", ");
      targetLabel = tm.name;
      systemPrompt = `Você coordena a equipe "${tm.name}" (Objetivo: ${tm.goal}). Membros disponíveis: ${membersDesc}. Delegue os passos claramente em PT-BR.`;
    }
  }

  addChatBubble("Paulo", text, false);
  input.value = "";
  document.getElementById("exec-subtitle").textContent = `Executando com ${targetLabel}...`;
  document.getElementById("step-2").classList.add("active");
  document.getElementById("step-3").classList.remove("done");
  addLog(`[EXEC] Delegado para ${targetLabel}: ${text}`, "exec");

  const isLocal = ["localhost", "127.0.0.1"].includes(window.location.hostname);
  const endpoint = isLocal && baseUrl.includes("free.wootech.com.br")
    ? "/api/freellm/chat/completions"
    : `${baseUrl}/chat/completions`;

  try {
    const resp = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": `Bearer ${apiKey}` },
      body: JSON.stringify({
        model: "auto",
        messages: [
          { role: "system", content: systemPrompt },
          { role: "user", content: text },
        ],
      }),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();
    const reply = data?.choices?.[0]?.message?.content || "Sem resposta do modelo.";
    addChatBubble(targetLabel, reply, true);
    addLog(`[INFO] ${targetLabel} concluiu a resposta.`, "info");
    document.getElementById("step-3").classList.add("done");
    document.getElementById("exec-subtitle").textContent = `Concluído por ${targetLabel}`;
  } catch (err) {
    addChatBubble("ATON", `Erro ao chamar FreeLLM (${err.message}). Verifique se node apps\\web-pwa\\dev-server.mjs está rodando.`, true);
    addLog(`[EXEC] Erro: ${err.message}`, "exec");
  }
});

// ---- CONFIGURAÇÃO FREELLM ----
const keyInput = document.getElementById("freellm-api-key");
const urlInput = document.getElementById("freellm-base-url");
const keyStatus = document.getElementById("freellm-key-status");
if (localStorage.getItem("aton_freellm_base_url")) urlInput.value = localStorage.getItem("aton_freellm_base_url");
if (localStorage.getItem("aton_freellm_api_key")) {
  keyInput.value = localStorage.getItem("aton_freellm_api_key");
  keyStatus.textContent = "Chave FreeLLM carregada neste navegador.";
}
document.getElementById("toggle-freellm-key").addEventListener("click", (e) => {
  keyInput.type = keyInput.type === "password" ? "text" : "password";
  e.target.textContent = keyInput.type === "password" ? "Mostrar" : "Ocultar";
});
document.getElementById("save-freellm-key").addEventListener("click", () => {
  localStorage.setItem("aton_freellm_api_key", keyInput.value.trim());
  localStorage.setItem("aton_freellm_base_url", urlInput.value.trim() || "https://free.wootech.com.br/v1");
  keyStatus.textContent = "Chave FreeLLM salva!";
});
document.getElementById("clear-freellm-key").addEventListener("click", () => {
  localStorage.removeItem("aton_freellm_api_key");
  keyInput.value = "";
  keyStatus.textContent = "Chave removida.";
});

// Inicializar
renderQueue();
renderAgentsAndTeams();
if ("serviceWorker" in navigator) navigator.serviceWorker.register("./sw.js").catch(() => {});
