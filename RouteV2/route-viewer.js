/**
 * Renders route.v2.xml as an eiConsole-style node graph.
 * Styles follow RouteV2/route-node-editor.css (ported to web).
 */
(function () {
  const XML_URL = "./route.v2.xml";
  const PAD = 80;

  const KIND_LABEL = {
    listener: "Listener",
    processor: "Processor",
    transform: "Transform",
    routing: "Routing",
    transport: "Transport",
    "post-processor": "Post-Processor",
  };

  const state = {
    route: null,
    nodes: new Map(),
    modules: new Map(),
    connections: [],
    selectedId: null,
    scale: 0.55,
    panX: 0,
    panY: 0,
  };

  const el = {
    title: document.getElementById("route-title"),
    meta: document.getElementById("route-meta"),
    status: document.getElementById("status"),
    tree: document.getElementById("tree"),
    config: document.getElementById("config"),
    editor: document.getElementById("graph-editor"),
    world: document.getElementById("graph-world"),
    nodesLayer: document.getElementById("node-layer"),
    svg: document.getElementById("connection-layer"),
    minimap: document.getElementById("minimap-canvas"),
    locator: document.getElementById("minimap-locator"),
  };

  function fallbackKind(label, inboundCount) {
    const t = (label || "").toLowerCase();
    if (/conditional\s*router|node\s*router|\brouter\b/.test(t)) return "routing";
    if (/listener|dir listener|directory listener/.test(t) || inboundCount === 0) return "listener";
    if (/doctype route|invalid creds|missing required/.test(t)) return "transport";
    return "processor";
  }

  function applyModuleMeta(node, mod) {
    if (!mod) return;
    node.kind = mod.kind || node.kind;
    node.kindTitle = mod.displayType || node.kindTitle;
    node.module = mod;
    if (mod.name) node.label = mod.name;
  }

  function parseRoute(xmlText) {
    const doc = new DOMParser().parseFromString(xmlText, "application/xml");
    if (doc.querySelector("parsererror")) {
      throw new Error("Failed to parse route.v2.xml");
    }
    const root = doc.documentElement;

    const inbound = new Map();
    root.querySelectorAll("Connections > Connection").forEach((c) => {
      const tid = c.getAttribute("targetNodeId");
      inbound.set(tid, (inbound.get(tid) || 0) + 1);
    });

    const nodes = [];
    root.querySelectorAll("Nodes > Node").forEach((n) => {
      const label = n.getAttribute("label") || "Untitled";
      const id = n.getAttribute("id");
      const kind = fallbackKind(label, inbound.get(id) || 0);
      nodes.push({
        id,
        moduleId: n.getAttribute("moduleId"),
        label,
        kind,
        kindTitle: KIND_LABEL[kind] || "Module",
        module: null,
        x: parseFloat(n.getAttribute("x")) || 0,
        y: parseFloat(n.getAttribute("y")) || 0,
        width: parseFloat(n.getAttribute("width")) || 192,
        height: parseFloat(n.getAttribute("height")) || 72,
      });
    });

    const connections = [];
    root.querySelectorAll("Connections > Connection").forEach((c) => {
      connections.push({
        id: c.getAttribute("id"),
        sourceNodeId: c.getAttribute("sourceNodeId"),
        targetNodeId: c.getAttribute("targetNodeId"),
        sourceConnector: c.getAttribute("sourceConnector") || "right-output",
        targetConnector: c.getAttribute("targetConnector") || "left-input",
        condition: c.getAttribute("condition") === "true",
      });
    });

    return {
      id: root.getAttribute("id"),
      name: root.getAttribute("name") || "Route",
      version: root.getAttribute("version") || "",
      nodes,
      connections,
    };
  }

  function bounds(nodes) {
    let minX = Infinity,
      minY = Infinity,
      maxX = -Infinity,
      maxY = -Infinity;
    nodes.forEach((n) => {
      minX = Math.min(minX, n.x);
      minY = Math.min(minY, n.y);
      maxX = Math.max(maxX, n.x + n.width);
      maxY = Math.max(maxY, n.y + n.height);
    });
    if (!nodes.length) return { minX: 0, minY: 0, maxX: 800, maxY: 600, w: 800, h: 600 };
    return {
      minX,
      minY,
      maxX,
      maxY,
      w: maxX - minX,
      h: maxY - minY,
    };
  }

  function routerOutputs(nodeId) {
    return state.connections
      .filter((c) => c.sourceNodeId === nodeId && c.sourceConnector.startsWith("router-output"))
      .map((c) => c.sourceConnector);
  }

  function portPoint(node, connector, isSource) {
    const outs = routerOutputs(node.id);
    if (connector.startsWith("router-output") && outs.length) {
      const idx = Math.max(0, outs.indexOf(connector));
      const count = outs.length;
      const y = node.y + (node.height * (idx + 1)) / (count + 1);
      return { x: node.x + node.width, y };
    }
    if (connector.startsWith("router-input") || connector === "left-input") {
      return { x: node.x, y: node.y + node.height / 2 };
    }
    return { x: node.x + node.width, y: node.y + node.height / 2 };
  }

  function bezierPath(x1, y1, x2, y2) {
    const dx = Math.max(60, Math.abs(x2 - x1) * 0.45);
    return `M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}`;
  }

  function arrowHead(x2, y2) {
    const s = 7;
    return `M ${x2} ${y2} L ${x2 - s} ${y2 - s * 0.55} L ${x2 - s} ${y2 + s * 0.55} Z`;
  }

  function selectNode(id) {
    state.selectedId = id;
    el.nodesLayer.querySelectorAll(".route-node").forEach((n) => {
      n.classList.toggle("selected", n.dataset.id === id);
    });
    el.tree.querySelectorAll(".tree-item").forEach((n) => {
      n.classList.toggle("selected", n.dataset.id === id);
    });
    renderConnections();
    renderConfig();
  }

  function renderTree() {
    el.tree.innerHTML = "";
    const byKind = {};
    state.route.nodes.forEach((n) => {
      (byKind[n.kind] || (byKind[n.kind] = [])).push(n);
    });
    const order = ["listener", "processor", "transform", "routing", "transport", "post-processor"];
    order.forEach((kind) => {
      const list = byKind[kind];
      if (!list) return;
      list
        .slice()
        .sort((a, b) => a.x - b.x || a.y - b.y)
        .forEach((n) => {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "tree-item";
          btn.dataset.id = n.id;
          btn.innerHTML = `<span class="tree-dot" style="background:${stripeColor(n.kind)}"></span><span class="label" title="${escapeAttr(n.label)}">${escapeHtml(n.label)}</span>`;
          btn.addEventListener("click", () => {
            selectNode(n.id);
            centerOn(n);
          });
          el.tree.appendChild(btn);
        });
    });
  }

  function stripeColor(kind) {
    return (
      {
        listener: "#2d8c9e",
        processor: "#4f75c8",
        transform: "#7a63c5",
        routing: "#b65a87",
        transport: "#2f8f64",
        "post-processor": "#7b8d37",
      }[kind] || "#7a8ca8"
    );
  }

  function renderConfig() {
    const n = state.nodes.get(state.selectedId);
    if (!n) {
      el.config.innerHTML = `<p class="config-empty">Select a node to view its module configuration from <code>modules/</code>.</p>`;
      return;
    }
    const mod = n.module || state.modules.get(n.moduleId);
    el.config.innerHTML = window.RouteModuleConfig.renderSummary(mod, state.route.name, n);
  }

  function renderNodes() {
    const b = bounds(state.route.nodes);
    const offsetX = -b.minX + PAD;
    const offsetY = -b.minY + PAD;
    state.offsetX = offsetX;
    state.offsetY = offsetY;

    el.world.style.width = `${b.w + PAD * 2}px`;
    el.world.style.height = `${b.h + PAD * 2}px`;
    el.nodesLayer.style.width = el.world.style.width;
    el.nodesLayer.style.height = el.world.style.height;
    el.svg.setAttribute("width", b.w + PAD * 2);
    el.svg.setAttribute("height", b.h + PAD * 2);
    el.svg.style.width = el.world.style.width;
    el.svg.style.height = el.world.style.height;

    el.nodesLayer.innerHTML = "";
    state.route.nodes.forEach((n) => {
      const node = document.createElement("div");
      node.className = `route-node route-node-${n.kind}`;
      node.dataset.id = n.id;
      node.style.left = `${n.x + offsetX}px`;
      node.style.top = `${n.y + offsetY}px`;
      node.style.width = `${n.width}px`;
      node.style.height = `${n.height}px`;
      node.innerHTML = `
        <div class="route-node-content">
          <div class="route-node-kind">${escapeHtml(n.kindTitle)}</div>
          <div class="route-node-name" title="${escapeAttr(n.label)}">${escapeHtml(n.label)}</div>
        </div>
        <div class="route-node-stripe"></div>
        <span class="route-connector-dot route-connector-input"></span>
        <span class="route-connector-dot route-connector-output"></span>
      `;
      const outs = routerOutputs(n.id);
      if (outs.length > 1) {
        node.querySelector(".route-connector-output").remove();
        outs.forEach((conn, idx) => {
          const dot = document.createElement("span");
          dot.className = "route-connector-dot route-connector-router";
          dot.style.top = `${((idx + 1) / (outs.length + 1)) * 100}%`;
          node.appendChild(dot);
        });
      }
      node.addEventListener("click", (e) => {
        e.stopPropagation();
        selectNode(n.id);
      });
      el.nodesLayer.appendChild(node);
    });
  }

  function renderConnections() {
    const ox = state.offsetX;
    const oy = state.offsetY;
    let html = "";
    state.connections.forEach((c) => {
      const s = state.nodes.get(c.sourceNodeId);
      const t = state.nodes.get(c.targetNodeId);
      if (!s || !t) return;
      const p1 = portPoint(s, c.sourceConnector, true);
      const p2 = portPoint(t, c.targetConnector, false);
      const x1 = p1.x + ox;
      const y1 = p1.y + oy;
      const x2 = p2.x + ox;
      const y2 = p2.y + oy;
      const sel = state.selectedId === s.id || state.selectedId === t.id ? " selected" : "";
      html += `<path class="default-connection${sel}" d="${bezierPath(x1, y1, x2, y2)}" />`;
      html += `<path class="default-connection-arrow${sel}" d="${arrowHead(x2, y2)}" />`;
    });
    el.svg.innerHTML = html;
  }

  function applyTransform() {
    el.world.style.transform = `translate(${state.panX}px, ${state.panY}px) scale(${state.scale})`;
    drawMinimap();
  }

  function fitToView() {
    const b = bounds(state.route.nodes);
    const vw = el.editor.clientWidth;
    const vh = el.editor.clientHeight;
    const scale = Math.min(vw / (b.w + PAD * 2), vh / (b.h + PAD * 2), 1) * 0.92;
    state.scale = Math.max(0.2, scale);
    state.panX = (vw - (b.w + PAD * 2) * state.scale) / 2;
    state.panY = (vh - (b.h + PAD * 2) * state.scale) / 2;
    applyTransform();
  }

  function centerOn(n) {
    const vw = el.editor.clientWidth;
    const vh = el.editor.clientHeight;
    const cx = (n.x + state.offsetX + n.width / 2) * state.scale;
    const cy = (n.y + state.offsetY + n.height / 2) * state.scale;
    state.panX = vw / 2 - cx;
    state.panY = vh / 2 - cy;
    applyTransform();
  }

  function drawMinimap() {
    const canvas = el.minimap;
    const ctx = canvas.getContext("2d");
    const dpr = window.devicePixelRatio || 1;
    const cssW = canvas.clientWidth;
    const cssH = canvas.clientHeight;
    canvas.width = cssW * dpr;
    canvas.height = cssH * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, cssW, cssH);
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, cssW, cssH);

    const b = bounds(state.route.nodes);
    const worldW = b.w + PAD * 2;
    const worldH = b.h + PAD * 2;
    const s = Math.min(cssW / worldW, cssH / worldH);

    state.route.nodes.forEach((n) => {
      ctx.fillStyle = "#edf3fb";
      ctx.strokeStyle = "#93a4bd";
      ctx.lineWidth = 1;
      const x = (n.x - b.minX + PAD) * s;
      const y = (n.y - b.minY + PAD) * s;
      ctx.fillRect(x, y, n.width * s, n.height * s);
      ctx.strokeRect(x, y, n.width * s, n.height * s);
    });

    const loc = el.locator;
    const viewW = el.editor.clientWidth / state.scale;
    const viewH = el.editor.clientHeight / state.scale;
    const lx = (-state.panX / state.scale) * s;
    const ly = (-state.panY / state.scale) * s;
    loc.style.left = `${Math.max(0, lx)}px`;
    loc.style.top = `${Math.max(0, ly)}px`;
    loc.style.width = `${viewW * s}px`;
    loc.style.height = `${viewH * s}px`;
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }
  function escapeAttr(s) {
    return escapeHtml(s).replace(/'/g, "&#39;");
  }

  function wireControls() {
    document.getElementById("zoom-in").addEventListener("click", () => {
      state.scale = Math.min(2, state.scale * 1.15);
      applyTransform();
    });
    document.getElementById("zoom-out").addEventListener("click", () => {
      state.scale = Math.max(0.15, state.scale / 1.15);
      applyTransform();
    });
    document.getElementById("zoom-fit").addEventListener("click", fitToView);
    document.getElementById("zoom-100").addEventListener("click", () => {
      state.scale = 1;
      applyTransform();
    });

    el.editor.addEventListener("click", () => selectNode(null));

    let dragging = false;
    let lastX = 0;
    let lastY = 0;
    el.editor.addEventListener("pointerdown", (e) => {
      if (e.target.closest(".route-node") || e.target.closest(".hyperlink")) return;
      dragging = true;
      lastX = e.clientX;
      lastY = e.clientY;
      el.editor.classList.add("dragging");
      el.editor.setPointerCapture(e.pointerId);
    });
    el.editor.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      state.panX += e.clientX - lastX;
      state.panY += e.clientY - lastY;
      lastX = e.clientX;
      lastY = e.clientY;
      applyTransform();
    });
    el.editor.addEventListener("pointerup", () => {
      dragging = false;
      el.editor.classList.remove("dragging");
    });
    el.editor.addEventListener(
      "wheel",
      (e) => {
        e.preventDefault();
        const factor = e.deltaY < 0 ? 1.08 : 1 / 1.08;
        const prev = state.scale;
        state.scale = Math.min(2, Math.max(0.15, state.scale * factor));
        const rect = el.editor.getBoundingClientRect();
        const mx = e.clientX - rect.left;
        const my = e.clientY - rect.top;
        state.panX = mx - ((mx - state.panX) * state.scale) / prev;
        state.panY = my - ((my - state.panY) * state.scale) / prev;
        applyTransform();
      },
      { passive: false }
    );

    window.addEventListener("resize", () => {
      applyTransform();
    });
  }

  async function boot() {
    wireControls();
    el.status.textContent = "Loading route.v2.xml…";
    try {
      const res = await fetch(XML_URL);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const text = await res.text();
      const route = parseRoute(text);
      state.route = route;
      state.connections = route.connections;

      el.status.textContent = "Loading modules…";
      const moduleIds = route.nodes.map((n) => n.moduleId).filter(Boolean);
      state.modules = await window.RouteModuleConfig.loadModules(moduleIds);
      route.nodes.forEach((n) => applyModuleMeta(n, state.modules.get(n.moduleId)));
      state.nodes = new Map(route.nodes.map((n) => [n.id, n]));

      const loaded = state.modules.size;
      el.title.textContent = route.name;
      el.meta.textContent = `${route.nodes.length} modules (${loaded} configs) · ${route.connections.length} connections · v${route.version}`;
      renderTree();
      renderNodes();
      renderConnections();
      renderConfig();
      fitToView();
      el.status.textContent = "Ready";
    } catch (err) {
      el.status.textContent = "Load failed";
      el.config.innerHTML = `<p class="config-empty">Could not load route/modules. Serve this folder over HTTP.<br><br>${escapeHtml(err.message)}</p>`;
      console.error(err);
    }
  }

  boot();
})();
