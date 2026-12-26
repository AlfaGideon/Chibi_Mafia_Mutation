(async function () {
  "use strict";
  const REPO = "AlfaGideon/Chibi_Mafia_Mutation";
  const WORKFLOW_FILE = "astra-review.yml";
  const RUN_PAGE = `https://github.com/${REPO}/actions/workflows/${WORKFLOW_FILE}`;
  const ACTIONS_PAGE = `https://github.com/${REPO}/actions`;
  const NAMES = {
    don: "Дон", mafia: "Мафия", civilian: "Мирный", sheriff: "Шериф",
    doctor: "Доктор", mutant: "Мутант", terrorist: "Террорист",
    werewolf_human: "Оборотень · человек", werewolf_beast: "Оборотень · зверь",
    night_butterfly: "Ночная бабочка", night_butterfly_bunny: "Ночная бабочка · кролик",
    sergeant: "Сержант"
  };
  const MODEL_CHOICES = {
    auto:     { model: "gpt-6.3-astra",    auto_pick_model: true,  label: "Авто (подбор с ключа)" },
    astra:    { model: "gpt-6.3-astra",    auto_pick_model: true,  label: "GPT 6.3 Astra" },
    deepseek: { model: "deepseek-v4-flash", auto_pick_model: false, label: "DeepSeek Flash" }
  };

  const $ = (id) => document.getElementById(id);
  const chipsBox = $("charChips"), statusBox = $("status");
  const selected = new Set();
  let allSlugs = [];

  function setStatus(text, kind) {
    statusBox.className = "status show " + (kind || "info");
    statusBox.innerHTML = text;
  }
  function updateCount() {
    $("selCount").textContent = selected.size ? `Выбрано: ${selected.size}` : "Никто не выбран";
  }

  // ---- character chips from the same data.json as the gallery ----
  try {
    const res = await fetch("data.json", { cache: "no-cache" });
    if (!res.ok) throw new Error(res.status);
    const data = await res.json();
    allSlugs = data.characters.map((c) => c.slug);
    chipsBox.innerHTML = "";
    for (const ch of data.characters) {
      const front = (ch.views && ch.views.front) || "";
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip";
      btn.dataset.slug = ch.slug;
      btn.innerHTML = `<img loading="lazy" src="${front}" alt=""><span class="chip-name">${NAMES[ch.slug] || ch.slug.replace(/_/g, " ")}</span>`;
      btn.addEventListener("click", () => {
        if (selected.has(ch.slug)) { selected.delete(ch.slug); btn.classList.remove("selected"); }
        else { selected.add(ch.slug); btn.classList.add("selected"); }
        updateCount(); saveForm();
      });
      chipsBox.appendChild(btn);
    }
  } catch (e) {
    chipsBox.innerHTML = '<p class="loading">Не удалось загрузить каталог персонажей. Откройте главную страницу — там каталог подгрузится.</p>';
  }
  updateCount();

  $("selectAll").addEventListener("click", () => {
    document.querySelectorAll(".chip").forEach((b) => { selected.add(b.dataset.slug); b.classList.add("selected"); });
    updateCount(); saveForm();
  });
  $("selectNone").addEventListener("click", () => {
    selected.clear();
    document.querySelectorAll(".chip").forEach((b) => b.classList.remove("selected"));
    updateCount(); saveForm();
  });

  // ---- form state persisted in this browser only ----
  function currentModel() {
    const checked = document.querySelector('input[name="modelChoice"]:checked');
    return MODEL_CHOICES[checked ? checked.value : "auto"];
  }
  function collect() {
    if (!selected.size) return null;
    return {
      slugs: selected.size === allSlugs.length ? "all" : [...selected].join(", "),
      ...currentModel(),
      wish: $("wish").value.trim(),
      apply: $("apply").checked
    };
  }
  function paramsText(p) {
    return [
      "mode: review",
      `slugs: ${p.slugs}`,
      `model: ${p.model}`,
      `auto_pick_model: ${p.auto_pick_model ? "включено" : "выключено"}`,
      `wish: ${p.wish || "(пусто)"}`,
      `apply_corrections: ${p.apply ? "включено (галочка)" : "выключено"}`
    ].join("\n");
  }
  function saveForm() {
    try {
      localStorage.setItem("astraForm", JSON.stringify({
        selected: [...selected], wish: $("wish").value, apply: $("apply").checked,
        model: (document.querySelector('input[name="modelChoice"]:checked') || {}).value || "auto"
      }));
    } catch (e) { /* private mode — ignore */ }
  }
  function restoreForm() {
    try {
      const saved = JSON.parse(localStorage.getItem("astraForm") || "{}");
      (saved.selected || []).forEach((slug) => {
        const btn = document.querySelector(`.chip[data-slug="${slug}"]`);
        if (btn) { selected.add(slug); btn.classList.add("selected"); }
      });
      if (saved.wish) $("wish").value = saved.wish;
      $("apply").checked = !!saved.apply;
      if (saved.model) {
        const radio = document.querySelector(`input[name="modelChoice"][value="${saved.model}"]`);
        if (radio) radio.checked = true;
      }
      updateCount();
    } catch (e) { /* ignore */ }
  }
  $("wish").addEventListener("input", saveForm);
  $("apply").addEventListener("change", saveForm);
  document.querySelectorAll('input[name="modelChoice"]').forEach((r) => r.addEventListener("change", saveForm));
  restoreForm();

  // ---- token (optional, stored only in this browser) ----
  const TOKEN_KEY = "ghLauncherToken";
  function savedToken() {
    try { return (localStorage.getItem(TOKEN_KEY) || "").trim(); } catch (e) { return ""; }
  }
  function refreshTokenState() {
    $("tokenState").textContent = savedToken()
      ? "Токен сохранён в этом браузере — зелёная кнопка запускает проверку сразу отсюда."
      : "Токен не задан — зелёная кнопка откроет страницу запуска на GitHub (безопасный путь по умолчанию).";
  }
  $("saveToken").addEventListener("click", () => {
    const v = $("token").value.trim();
    if (!v) { setStatus("Вставьте токен в поле выше или просто закройте этот блок — можно запускать и без токена.", "info"); return; }
    try { localStorage.setItem(TOKEN_KEY, v); } catch (e) { /* ignore */ }
    $("token").value = "";
    refreshTokenState();
    setStatus("Токен сохранён только в этом браузере телефона. Теперь зелёная кнопка запускает проверку сразу отсюда.", "ok");
  });
  $("clearToken").addEventListener("click", () => {
    try { localStorage.removeItem(TOKEN_KEY); } catch (e) { /* ignore */ }
    $("token").value = "";
    refreshTokenState();
  });
  refreshTokenState();

  // ---- copy params (for the no-token path) ----
  $("copyBtn").addEventListener("click", async () => {
    const p = collect();
    if (!p) { setStatus("Сначала выберите хотя бы одного персонажа (шаг 1).", "err"); return; }
    try {
      await navigator.clipboard.writeText(paramsText(p));
      setStatus("Параметры скопированы. Теперь откройте страницу запуска на GitHub (кнопка ниже), нажмите «Run workflow» и вставьте текст — значения полей подписаны теми же именами.", "ok");
    } catch (e) {
      setStatus("Не получилось скопировать автоматически. Значения такие:<br><code>" + paramsText(p).replace(/\n/g, "<br>") + "</code>", "info");
    }
  });

  // ---- run ----
  $("runBtn").addEventListener("click", async () => {
    const p = collect();
    if (!p) { setStatus("Сначала выберите хотя бы одного персонажа (шаг 1) — нажимайте на картинки.", "err"); return; }
    const token = $("token").value.trim() || savedToken();
    if (!token) {
      // No token: copy params and open the GitHub run page (still one tap from here).
      try { await navigator.clipboard.writeText(paramsText(p)); } catch (e) { /* ignore */ }
      setStatus("Токен не задан, поэтому открываю страницу запуска на GitHub. Параметры уже скопированы: нажмите там <strong>Run workflow</strong> и вставьте их в поля (slugs / model / wish). Готово — дальше GitHub работает сам, итог будет на странице запуска в разделе Summary.", "info");
      window.open(RUN_PAGE, "_blank");
      return;
    }
    const btn = $("runBtn");
    let launched = false;
    btn.disabled = true;
    setStatus("Запускаю проверку на GitHub…", "info");
    try {
      const resp = await fetch(
        `https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW_FILE}/dispatches`,
        {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${token}`,
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            ref: "main",
            inputs: {
              mode: "review",
              slugs: p.slugs,
              model: p.model,
              base_url: "https://lachuga.shop/api/llm/v1",
              api_style: "chat",
              auto_pick_model: p.auto_pick_model,
              apply_corrections: p.apply,
              wish: p.wish
            }
          })
        });
      if (resp.status === 204) {
        launched = true;
        // Anti-double-tap lockout: a second launch would burn a second full
        // set of model calls. Keep the button locked for 90s with countdown.
        const origLabel = btn.textContent;
        let left = 90;
        btn.textContent = `Уже запущено… ${left}с (не нажимайте снова)`;
        const timer = setInterval(() => {
          left -= 1;
          if (left <= 0) {
            clearInterval(timer);
            btn.disabled = false;
            btn.textContent = origLabel;
          } else {
            btn.textContent = `Уже запущено… ${left}с (не нажимайте снова)`;
          }
        }, 1000);
        setStatus(`Проверка запущена! 🎉 Откройте <a href="${ACTIONS_PAGE}" target="_blank" rel="noopener">вкладку Actions</a> — сейчас там работает запуск «Astra texture review». Когда он закончится (обычно 1–3 минуты), откройте его: вверху, в разделе <strong>Summary</strong>, будет отчёт, а картинки-листы, JSON и сами .glb модельки — в файлах артефактов внизу страницы запуска.`, "ok");
      } else {
        let msg = "";
        try { msg = (await resp.json()).message || ""; } catch (e) { /* ignore */ }
        throw new Error(`HTTP ${resp.status} ${msg}`.trim());
      }
    } catch (e) {
      setStatus(`Не получилось запустить напрямую (${e.message}). Для запуска нужно право <strong>Actions: Read and write</strong> И доступ токена именно к этому репозиторию («Only select repositories» с этим репозиторием отмечен). Токен только с «Read-only» не чинится — создайте новый по ссылке в блоке токена ниже. Откройте <a href="${RUN_PAGE}" target="_blank" rel="noopener">страницу запуска на GitHub</a> и нажмите Run workflow там — параметры подставлены не будут, но поля можно заполнить по кнопке «Скопировать параметры».`, "err");
    } finally {
      if (!launched) btn.disabled = false;
    }
  });
})();
