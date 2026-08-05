/* PilotFish documentation search — MiniSearch + autocomplete */
(() => {
  const $ = (id) => document.getElementById(id);
  const qEl = $("q");
  const suggestEl = $("suggest");
  const resultsEl = $("results");
  const statusEl = $("status");
  const timingEl = $("timing");
  const filtersEl = $("filters");
  const statCount = $("stat-count");

  const state = {
    corpus: null,
    pageSearch: null,
    nameSearch: null,
    category: "All",
    activeSuggest: -1,
    suggestions: [],
    debounce: null,
  };

  function pdfUrl(path, page) {
    const base = `../Documents/${path}`;
    // Always deep-link a page so viewers open at a known page (default page 1).
    const n = page && page > 0 ? page : 1;
    return `${base}#page=${n}`;
  }

  function versionRank(v) {
    if (!v) return 0;
    if (v === "26R1.11") return 1000;
    if (v === "Custom") return 900;
    const m = /^(\d{2})R(\d+(?:\.\d+)?)$/.exec(v);
    if (m) return 100 + Number(m[1]) * 10 + Math.min(Number(m[2]), 9);
    if (v === "XCS") return 50;
    return 10;
  }

  function dedupeModules(docs) {
    const byKey = new Map();
    for (const d of docs) {
      const key = `${d.category}::${d.title}`;
      const prev = byKey.get(key);
      if (!prev || versionRank(d.version) > versionRank(prev.version)) {
        byKey.set(key, d);
      }
    }
    return [...byKey.values()];
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function tokenizeTerms(query) {
    return query
      .toLowerCase()
      .split(/[^a-z0-9_./+-]+/i)
      .filter((t) => t.length > 1);
  }

  function snippet(text, query, radius = 90) {
    if (!text) return "";
    const terms = tokenizeTerms(query);
    const lower = text.toLowerCase();
    let idx = -1;
    let hit = "";
    for (const t of terms) {
      const i = lower.indexOf(t);
      if (i !== -1 && (idx === -1 || i < idx)) {
        idx = i;
        hit = t;
      }
    }
    if (idx === -1) {
      const cut = text.slice(0, radius * 2).replace(/\s+/g, " ").trim();
      return escapeHtml(cut) + (text.length > radius * 2 ? "…" : "");
    }
    const start = Math.max(0, idx - radius);
    const end = Math.min(text.length, idx + hit.length + radius);
    let piece = text.slice(start, end).replace(/\s+/g, " ");
    let html = escapeHtml(piece);
    for (const t of terms) {
      const re = new RegExp(`(${t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})`, "ig");
      html = html.replace(re, "<mark>$1</mark>");
    }
    return `${start > 0 ? "…" : ""}${html}${end < text.length ? "…" : ""}`;
  }

  function buildIndexes(corpus) {
    const nameSearch = new MiniSearch({
      fields: ["title", "filename", "path", "category", "glue"],
      storeFields: ["title", "filename", "path", "category", "version", "pageCount"],
      searchOptions: { boost: { title: 4, filename: 3, glue: 3, path: 2 }, prefix: true, fuzzy: 0.15 },
    });
    nameSearch.addAll(
      corpus.docs.map((d) => ({
        ...d,
        id: `doc:${d.id}`,
        glue: `${d.title} ${d.filename} ${d.path}`.replace(/[-_./]+/g, " "),
      }))
    );


    const pageSearch = new MiniSearch({
      fields: ["title", "filename", "text", "path", "glue"],
      storeFields: ["title", "filename", "path", "category", "version", "page", "text", "docId"],
      searchOptions: {
        boost: { title: 2, filename: 2, glue: 2, text: 1 },
        prefix: true,
        fuzzy: 0.1,
        combineWith: "AND",
      },
    });
    pageSearch.addAll(
      corpus.pages.map((p) => ({
        ...p,
        glue: `${p.title} ${p.filename}`.replace(/[-_./]+/g, " "),
      }))
    );
    return { nameSearch, pageSearch };
  }

  const CAT_ORDER = [
    "All",
    "Transformations",
    "General",
    "Listeners",
    "Processors",
    "Routing",
    "Transports",
  ];

  function categoryList(corpus) {
    const counts = new Map();
    for (const d of corpus.docs) {
      counts.set(d.category, (counts.get(d.category) || 0) + 1);
    }
    const ordered = CAT_ORDER.filter((c) => c === "All" || counts.has(c));
    const rest = [...counts.keys()]
      .filter((c) => !CAT_ORDER.includes(c))
      .sort();
    return [...ordered, ...rest];
  }

  function renderFilters(cats) {
    filtersEl.innerHTML = cats
      .map(
        (c) =>
          `<button type="button" data-cat="${escapeHtml(c)}" aria-pressed="${
            c === state.category ? "true" : "false"
          }">${escapeHtml(c)}</button>`
      )
      .join("");
    filtersEl.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.category = btn.dataset.cat;
        filtersEl.querySelectorAll("button").forEach((b) => {
          b.setAttribute("aria-pressed", b === btn ? "true" : "false");
        });
        runSearch(qEl.value, { keepSuggest: false });
      });
    });
  }

  function filterCat(items, getCat) {
    if (state.category === "All") return items;
    return items.filter((x) => getCat(x) === state.category);
  }

  function buildSuggestions(query) {
    if (!query.trim()) return [];
    const names = filterCat(
      state.nameSearch.autoSuggest(query, { fuzzy: 0.2 }).slice(0, 6),
      () => "All"
    );
    // autoSuggest returns { suggestion, terms, score } — map to docs via search
    const nameHits = filterCat(
      state.nameSearch.search(query, { prefix: true, fuzzy: 0.2 }).slice(0, 8),
      (h) => h.category
    );
    const out = [];
    const seen = new Set();
    for (const h of nameHits) {
      if (seen.has(h.path)) continue;
      seen.add(h.path);
      out.push({
        kind: "PDF",
        label: h.title,
        sub: h.filename,
        path: h.path,
        page: null,
        score: h.score,
      });
      if (out.length >= 6) break;
    }
    const pageHits = filterCat(
      state.pageSearch.search(query, { prefix: true, fuzzy: 0.1 }).slice(0, 6),
      (h) => h.category
    );
    for (const h of pageHits) {
      const key = `${h.path}#${h.page}`;
      if (seen.has(key)) continue;
      seen.add(key);
      out.push({
        kind: "Page",
        label: `${h.title} · p.${h.page}`,
        sub: h.filename,
        path: h.path,
        page: h.page,
        score: h.score,
      });
      if (out.length >= 10) break;
    }
    // unused names bind silence lint when autoSuggest unused
    void names;
    return out;
  }

  function renderSuggest(items) {
    state.suggestions = items;
    state.activeSuggest = items.length ? 0 : -1;
    if (!items.length) {
      suggestEl.hidden = true;
      suggestEl.innerHTML = "";
      return;
    }
    suggestEl.hidden = false;
    suggestEl.innerHTML = items
      .map(
        (it, i) => `
      <button type="button" data-i="${i}" class="${i === 0 ? "active" : ""}">
        <span class="kind">${escapeHtml(it.kind)}</span>
        <span class="label">${escapeHtml(it.label)}</span>
        <span class="score">${it.score.toFixed(1)}</span>
        <span class="sub">${escapeHtml(it.sub)}</span>
      </button>`
      )
      .join("");
    suggestEl.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("mousedown", (e) => {
        e.preventDefault();
        chooseSuggestion(Number(btn.dataset.i));
      });
    });
  }

  function highlightSuggest() {
    suggestEl.querySelectorAll("button").forEach((btn, i) => {
      btn.classList.toggle("active", i === state.activeSuggest);
    });
  }

  function chooseSuggestion(i) {
    const it = state.suggestions[i];
    if (!it) return;
    suggestEl.hidden = true;
    if (it.page) {
      qEl.value = it.label.split(" · ")[0];
      window.open(pdfUrl(it.path, it.page), "_blank");
    } else {
      qEl.value = it.label;
    }
    runSearch(qEl.value, { keepSuggest: false });
  }

  function renderCards(cards) {
    if (!cards.length) {
      resultsEl.innerHTML = `<div class="empty">No matches. Try another term or clear the category filter.</div>`;
      return;
    }
    resultsEl.innerHTML = cards
      .map(
        (c, i) => {
          const isCatalog = c.kind === "catalog";
          const href = pdfUrl(c.path, isCatalog ? 1 : c.page || 1);
          return `
        <article class="card${isCatalog ? " catalog" : ""}" style="animation-delay:${Math.min(i, 16) * 12}ms">
          <div class="card-head">
            <a class="title" href="${href}" target="_blank" rel="noopener">${escapeHtml(c.title)}</a>
            <span class="badge">${escapeHtml(c.category || "")}</span>
            ${c.version ? `<span class="badge">${escapeHtml(c.version)}</span>` : ""}
            ${!isCatalog && c.page ? `<span class="badge page">p.${c.page}</span>` : ""}
            ${
              isCatalog && c.pageCount
                ? `<span class="badge page">${c.pageCount} page${c.pageCount === 1 ? "" : "s"}</span>`
                : ""
            }
          </div>
          <p class="path">${escapeHtml(c.path)}</p>
          ${c.snippet && !isCatalog ? `<p class="snippet">${c.snippet}</p>` : ""}
        </article>`;
        }
      )
      .join("");
  }

  function listAllModules() {
    const docs = dedupeModules(filterCat([...(state.corpus.docs || [])], (d) => d.category)).sort(
      (a, b) => {
        const c = a.category.localeCompare(b.category);
        return c || a.title.localeCompare(b.title);
      }
    );
    statusEl.textContent = `All modules — ${docs.length}${
      state.category !== "All" ? ` in ${state.category}` : ""
    }`;
    timingEl.textContent = "One card per module · opens at page 1";
    renderCards(
      docs.map((d) => ({
        title: d.title,
        path: d.path,
        category: d.category,
        version: d.version,
        pageCount: d.pageCount,
        kind: "catalog",
        page: 1,
        snippet: "",
      }))
    );
    renderSuggest([]);
  }

  function runSearch(query, { keepSuggest = true } = {}) {
    const q = query.trim();
    if (!state.pageSearch) return;
    if (!q) {
      listAllModules();
      return;
    }

    const t0 = performance.now();
    const nameHits = filterCat(
      state.nameSearch.search(q, { prefix: true, fuzzy: 0.2 }),
      (h) => h.category
    );
    const pageHits = filterCat(
      state.pageSearch.search(q, { prefix: true, fuzzy: 0.1 }),
      (h) => h.category
    );
    const ms = performance.now() - t0;

    const bestByDoc = new Map();
    for (const h of pageHits) {
      const prev = bestByDoc.get(h.docId);
      if (!prev || h.score > prev.score) bestByDoc.set(h.docId, h);
    }

    const cards = [];
    const shownPages = new Set();

    for (const h of nameHits.slice(0, 12)) {
      const best = bestByDoc.get(h.path.replace(/^doc:/, "")) || bestByDoc.get(h.id.replace(/^doc:/, ""));
      const docPath = h.path;
      const page = best ? best.page : 1;
      const text = best ? best.text : "";
      shownPages.add(`${docPath}#${page}`);
      cards.push({
        title: h.title,
        path: docPath,
        page,
        category: h.category,
        version: h.version,
        kind: "document",
        snippet: text ? snippet(text, q) : "Filename / path match",
      });
    }

    for (const h of pageHits) {
      const key = `${h.path}#${h.page}`;
      if (shownPages.has(key)) continue;
      shownPages.add(key);
      cards.push({
        title: h.title,
        path: h.path,
        page: h.page,
        category: h.category,
        version: h.version,
        kind: "page",
        snippet: snippet(h.text, q),
      });
      if (cards.length >= 40) break;
    }

    timingEl.textContent = `${ms.toFixed(1)} ms · ${nameHits.length} titles · ${pageHits.length} pages`;
    statusEl.textContent = cards.length
      ? `Showing ${cards.length} hits for "${q}"`
      : `No matches for "${q}"`;

    renderCards(cards);

    if (keepSuggest) renderSuggest(buildSuggestions(q));
    else renderSuggest([]);
  }

  function onInput() {
    clearTimeout(state.debounce);
    state.debounce = setTimeout(() => runSearch(qEl.value, { keepSuggest: true }), 60);
  }

  qEl.addEventListener("input", onInput);
  qEl.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown") {
      if (suggestEl.hidden || !state.suggestions.length) return;
      e.preventDefault();
      state.activeSuggest = Math.min(state.suggestions.length - 1, state.activeSuggest + 1);
      highlightSuggest();
    } else if (e.key === "ArrowUp") {
      if (suggestEl.hidden || !state.suggestions.length) return;
      e.preventDefault();
      state.activeSuggest = Math.max(0, state.activeSuggest - 1);
      highlightSuggest();
    } else if (e.key === "Enter") {
      if (!suggestEl.hidden && state.activeSuggest >= 0) {
        e.preventDefault();
        chooseSuggestion(state.activeSuggest);
      } else {
        runSearch(qEl.value, { keepSuggest: false });
      }
    } else if (e.key === "Escape") {
      renderSuggest([]);
      qEl.blur();
    }
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && document.activeElement !== qEl && e.target.tagName !== "INPUT") {
      e.preventDefault();
      qEl.focus();
      qEl.select();
    }
  });

  async function boot() {
    const t0 = performance.now();
    const res = await fetch("data/corpus.json", { cache: "no-cache" });
    if (!res.ok) throw new Error(`Failed to load corpus.json (${res.status}). Run build_index.py`);
    const corpus = await res.json();
    state.corpus = corpus;
    const idx = buildIndexes(corpus);
    state.nameSearch = idx.nameSearch;
    state.pageSearch = idx.pageSearch;
    statCount.textContent = `${corpus.pdfCount} PDFs · ${corpus.pageCount} pages`;
    renderFilters(categoryList(corpus));
    const ms = performance.now() - t0;
    statusEl.textContent = `Index ready in ${ms.toFixed(0)} ms`;
    timingEl.textContent = `Built ${new Date(corpus.builtAt).toLocaleString()}`;
    const params = new URLSearchParams(location.search);
    if (params.get("q")) {
      qEl.value = params.get("q");
      runSearch(qEl.value, { keepSuggest: true });
    } else {
      listAllModules();
    }
  }

  boot().catch((err) => {
    statusEl.textContent = String(err.message || err);
    resultsEl.innerHTML = `<div class="empty">Could not load the search index. Run:<br><code>python3 docs-search/build_index.py</code></div>`;
  });
})();
