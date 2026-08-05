/**
 * Parse and render PilotFish modules/*.xml for the route viewer.
 */
(function (global) {
  const TAG_KIND = {
    Listener: "listener",
    Processor: "processor",
    Transport: "transport",
    RoutingModule: "routing",
    Transform: "transform",
    "Post-Processor": "post-processor",
    PostProcessor: "post-processor",
  };

  const CONFIG_GROUPS = [
    {
      id: "basic",
      title: "Basic",
      keys: [
        "RequestPath",
        "Timeout",
        "TimeoutHandlingMechanism",
        "Synchronous",
        "RequireSSL",
        "HTTPHeaders",
        "SoapVersion",
        "PollingInterval",
        "TargetDirectory",
        "SourceDirectory",
        "FileName",
        "ExecuteProcessor",
        "AttributeScope",
        "ServiceName",
        "CallbackListenerName",
        "SelectionMode",
      ],
    },
    {
      id: "wsdl",
      title: "WSDL",
      keys: ["WsdlFile", "WsdlContentType", "ValidateAtListenerLevel"],
    },
    {
      id: "auth",
      title: "Authentication",
      keys: ["USE_BASIC_AUTH", "AUTH_FILE", "REALM"],
    },
    {
      id: "xpath",
      title: "XPath / Expressions",
      keys: [
        "XPathExpressions",
        "GlobalAttributeExpressions",
        "Namespaces",
        "Namespace",
        "XPath1Compatibility",
      ],
    },
    {
      id: "throttling",
      title: "Throttling",
      prefix: "Throttling",
    },
    {
      id: "inactivity",
      title: "Inactivity",
      keys: [
        "CheckInactivity",
        "InactivityTransactionCount",
        "InactivityPolling",
        "MonitoringTime",
        "InactivityExcludedDays",
        "InactivityIncludeErrors",
      ],
      prefix: "Inactivity",
    },
    {
      id: "advanced",
      title: "Advanced",
      keys: [
        "IS_TRIGGERABLE_LISTENER",
        "CLIAllowed",
        "RESTART_ON_ERROR_TAG",
        "FIFOQueueName",
        "FIFOQueueDelay",
      ],
      prefix: "TransactionLogging",
    },
    {
      id: "resources",
      title: "Resources",
      keys: ["AdditionalResources"],
    },
  ];

  function escapeHtml(s) {
    return String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function parseEipPairs(raw) {
    if (!raw || !String(raw).includes("eip_pair")) return null;
    const pairs = [];
    const re = /\[eip_pair:(.*?):eip_name:(.*?):eip_value\]/g;
    let m;
    while ((m = re.exec(raw))) {
      pairs.push({ name: m[1], value: m[2] });
    }
    return pairs.length ? pairs : null;
  }

  function formatValue(raw) {
    const pairs = parseEipPairs(raw);
    if (pairs) {
      return (
        `<table class="pair-table"><tbody>` +
        pairs
          .map(
            (p) =>
              `<tr><th>${escapeHtml(p.name)}</th><td><code>${escapeHtml(p.value)}</code></td></tr>`
          )
          .join("") +
        `</tbody></table>`
      );
    }
    if (raw === "" || raw == null) return `<span class="empty">(empty)</span>`;
    if (raw === "true" || raw === "false") return `<code>${raw}</code>`;
    return `<code>${escapeHtml(raw)}</code>`;
  }

  function kindFromTag(tag) {
    return TAG_KIND[tag] || "processor";
  }

  function displayType(mod) {
    if (!mod) return "Module";
    const t = mod.type || "";
    const tag = mod.tag || "";
    if (tag === "Listener" && !/listener/i.test(t)) return `${t} Listener`.trim();
    if (tag === "Processor" && !/processor/i.test(t)) return `${t} Processor`.trim();
    if (tag === "Transport" && !/transport/i.test(t)) return `${t} Transport`.trim();
    return t || tag || "Module";
  }

  function parseModuleXml(xmlText) {
    const doc = new DOMParser().parseFromString(xmlText, "application/xml");
    if (doc.querySelector("parsererror")) throw new Error("Invalid module XML");
    const root = doc.documentElement;
    const config = [];
    const cfg = root.querySelector("ModuleConfig");
    if (cfg) {
      Array.from(cfg.children).forEach((child) => {
        if (child.tagName === "RoutingPorts") {
          config.push({
            key: "RoutingPorts",
            special: "routingPorts",
            xml: child,
          });
          return;
        }
        config.push({
          key: child.tagName,
          value: child.textContent ?? "",
        });
      });
    }
    return {
      id: root.getAttribute("id"),
      name: root.getAttribute("name") || "",
      tag: root.getAttribute("tag") || "",
      type: root.getAttribute("type") || "",
      className: root.getAttribute("class") || "",
      version: root.getAttribute("version") || "",
      kind: kindFromTag(root.getAttribute("tag") || ""),
      displayType: null,
      config,
    };
  }

  function finalizeModule(mod) {
    if (!mod) return mod;
    mod.displayType = displayType(mod);
    return mod;
  }

  function renderRoutingPorts(xmlEl) {
    if (!xmlEl) return "";
    const mode = xmlEl.getAttribute("version") || "";
    const outputs = Array.from(xmlEl.querySelectorAll("outputs > output"));
    const inputs = Array.from(xmlEl.querySelectorAll("inputs > input"));
    let html = `<div class="routing-ports">`;
    if (inputs.length) {
      html += `<div class="rp-block"><div class="rp-label">Inputs</div><ul>`;
      inputs.forEach((i) => {
        html += `<li>${escapeHtml(i.getAttribute("name") || i.getAttribute("id"))}</li>`;
      });
      html += `</ul></div>`;
    }
    outputs.forEach((o, idx) => {
      const cond = o.querySelector("condition")?.textContent || "";
      const nss = Array.from(o.querySelectorAll("namespaces > namespace"))
        .map((n) => `${n.getAttribute("prefix")}=${n.getAttribute("uri")}`)
        .join(", ");
      html += `<div class="rp-rule">
        <div class="rp-title">${escapeHtml(o.getAttribute("name") || `Rule ${idx + 1}`)}
          <span class="badge">${escapeHtml(o.getAttribute("type") || "")}</span>
        </div>
        <div class="config-field"><label>Condition</label><div class="value"><code class="wrap">${escapeHtml(cond)}</code></div></div>
        ${nss ? `<div class="config-field"><label>Namespaces</label><div class="value"><code class="wrap">${escapeHtml(nss)}</code></div></div>` : ""}
      </div>`;
    });
    html += `</div>`;
    return html;
  }

  function groupEntries(entries) {
    const used = new Set();
    const groups = [];
    CONFIG_GROUPS.forEach((g) => {
      const items = [];
      entries.forEach((e) => {
        if (e.special || used.has(e.key)) return;
        const matchKey = g.keys && g.keys.includes(e.key);
        const matchPrefix = g.prefix && e.key.startsWith(g.prefix);
        if (matchKey || matchPrefix) {
          used.add(e.key);
          items.push(e);
        }
      });
      if (items.length) groups.push({ title: g.title, items });
    });
    const rest = entries.filter((e) => !e.special && !used.has(e.key));
    if (rest.length) groups.push({ title: "Other", items: rest });
    const specials = entries.filter((e) => e.special);
    return { groups, specials };
  }

  function renderConfigSections(mod) {
    if (!mod) return `<p class="config-empty">Module XML not found under <code>modules/</code>.</p>`;
    const { groups, specials } = groupEntries(mod.config);
    let html = "";
    specials.forEach((s) => {
      if (s.special === "routingPorts") {
        html += `<details class="cfg-section" open>
          <summary>Routing Ports</summary>
          <div class="cfg-body">${renderRoutingPorts(s.xml)}</div>
        </details>`;
      }
    });
    groups.forEach((g, i) => {
      html += `<details class="cfg-section"${i === 0 && !specials.length ? " open" : ""}>
        <summary>${escapeHtml(g.title)}</summary>
        <div class="cfg-body">
          <table class="cfg-table"><tbody>
            ${g.items
              .map(
                (e) =>
                  `<tr><th>${escapeHtml(e.key)}</th><td>${formatValue(e.value)}</td></tr>`
              )
              .join("")}
          </tbody></table>
        </div>
      </details>`;
    });
    if (!html) html = `<p class="config-empty">No ModuleConfig entries.</p>`;
    return html;
  }

  function renderSummary(mod, routeName, extra) {
    if (!mod) {
      return `
        <div class="config-field"><label>Name</label><div class="value">${escapeHtml(extra.label || "")}</div></div>
        <div class="config-field"><label>Module ID</label><div class="value"><code>${escapeHtml(extra.moduleId || "")}</code></div></div>
        <p class="config-empty">No matching file in <code>modules/${escapeHtml(extra.moduleId || "")}.xml</code></p>`;
    }
    return `
      <div class="config-field"><label>Selection</label><div class="value"><span class="badge">${escapeHtml(mod.tag || mod.kind)}</span></div></div>
      <div class="config-field"><label>Type</label><div class="value">${escapeHtml(mod.displayType)}</div></div>
      <div class="config-field"><label>Name</label><div class="value">${escapeHtml(mod.name)}</div></div>
      <div class="config-field"><label>Route</label><div class="value">${escapeHtml(routeName || "")}</div></div>
      <div class="config-field"><label>Module Class</label><div class="value"><code class="wrap">${escapeHtml(mod.className)}</code></div></div>
      <div class="config-field"><label>Module ID</label><div class="value"><code class="wrap">${escapeHtml(mod.id)}</code></div></div>
      <h3 class="cfg-heading">${escapeHtml(mod.displayType)}</h3>
      ${renderConfigSections(mod)}
    `;
  }

  async function loadModules(moduleIds) {
    const map = new Map();
    await Promise.all(
      moduleIds.map(async (id) => {
        if (!id) return;
        try {
          const res = await fetch(`./modules/${id}.xml`);
          if (!res.ok) return;
          const mod = finalizeModule(parseModuleXml(await res.text()));
          map.set(id, mod);
        } catch (err) {
          console.warn("Module load failed", id, err);
        }
      })
    );
    return map;
  }

  global.RouteModuleConfig = {
    loadModules,
    renderSummary,
    kindFromTag,
    displayType,
    escapeHtml,
  };
})(window);
