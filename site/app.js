(async function () {
  const NAMES = {
    don: "Дон", mafia: "Мафия", civilian: "Мирный", sheriff: "Шериф",
    doctor: "Доктор", mutant: "Мутант", terrorist: "Террорист",
    werewolf_human: "Оборотень · человек", werewolf_beast: "Оборотень · зверь",
    night_butterfly: "Ночная бабочка", night_butterfly_bunny: "Ночная бабочка · кролик",
    sergeant: "Сержант"
  };
  const VIEW_LABELS = { front: "спереди", back: "сзади", left: "слева", right: "справа" };

  let data;
  try {
    const res = await fetch("data.json", { cache: "no-cache" });
    if (!res.ok) throw new Error(res.status);
    data = await res.json();
  } catch (e) {
    document.getElementById("charGrid").innerHTML =
      '<p class="loading">Каталог ещё не собран. Запусти воркфлоу «Deploy GitHub Pages» во вкладке Actions.</p>';
    return;
  }

  document.getElementById("statChars").textContent = data.characters_total_png;
  document.getElementById("statItems").textContent = data.items_total_png;
  document.getElementById("statSlugs").textContent = data.characters.length;

  // Flip card: front = reference image, back = rotatable 3D model (<model-viewer>).
  // The GLB is loaded lazily on first flip to save mobile traffic.
  function wrapFlip(card) {
    const inner = document.createElement("div");
    inner.className = "flip-inner";
    const front = document.createElement("div");
    front.className = "face front-face";
    while (card.firstChild) front.appendChild(card.firstChild);
    inner.appendChild(front);
    card.appendChild(inner);
    return inner;
  }

  function addFlipBack(card, inner, modelUrl, title) {
    card.classList.add("flip-card");
    const back = document.createElement("div");
    back.className = "face back-face";
    const viewer = document.createElement("model-viewer");
    viewer.setAttribute("camera-controls", "");
    viewer.setAttribute("auto-rotate", "");
    viewer.setAttribute("autoplay", "");
    viewer.setAttribute("animation-name", "idle");
    viewer.setAttribute("rotation-per-second", "24deg");
    viewer.setAttribute("alt", title + " — 3D-модель");
    viewer.textContent = "3D-модель не загрузилась (нужен интернет и WebGL).";
    back.appendChild(viewer);
    const note = document.createElement("p");
    note.className = "note";
    note.textContent = "Крути модель пальцем · щипок — зум";
    back.appendChild(note);
    const btnBack = document.createElement("button");
    btnBack.type = "button";
    btnBack.className = "flip-btn";
    btnBack.textContent = "↩ К картинке";
    back.appendChild(btnBack);
    inner.appendChild(back);

    let loaded = false;
    const toggle = () => {
      if (!loaded) { viewer.setAttribute("src", modelUrl); loaded = true; }
      card.classList.toggle("flipped");
    };
    card.querySelectorAll("[data-flip]").forEach((b) => b.addEventListener("click", toggle));
    btnBack.addEventListener("click", toggle);
  }

  const charGrid = document.getElementById("charGrid");
  charGrid.innerHTML = "";
  for (const ch of data.characters) {
    const card = document.createElement("article");
    card.className = "card";
    const views = ch.views;
    const front = views.front || Object.values(views)[0] || "";
    const title = NAMES[ch.slug] || ch.slug.replace(/_/g, " ");
    let viewsHtml = "";
    for (const v of ["front", "back", "left", "right"]) {
      if (views[v]) {
        viewsHtml += `<a href="${views[v]}" target="_blank" rel="noopener" title="${VIEW_LABELS[v]}"><img loading="lazy" src="${views[v]}" alt="${title} — ${VIEW_LABELS[v]}"></a>`;
      }
    }
    card.innerHTML = `
      <a href="${front}" target="_blank" rel="noopener"><img class="main-img" loading="lazy" src="${front}" alt="${title}"></a>
      <h3>${title}</h3>
      <p class="note">slug: <code>${ch.slug}</code> · ${Object.keys(views).length} вида${ch.model ? " · есть 3D" : ""}</p>
      <div class="views">${viewsHtml}</div>
      ${ch.model ? '<button type="button" class="flip-btn" data-flip>🔄 Показать 3D-модель</button>' : ""}
      ${ch.model ? `<p class="dl-row"><a class="dl-btn" href="${ch.model}" download="${ch.slug}.glb">⬇ Скачать 3D-модель (.glb)</a></p>` : ""}`;
    charGrid.appendChild(card);
    if (ch.model) addFlipBack(card, wrapFlip(card), ch.model, title);
  }

  const itemGrid = document.getElementById("itemGrid");
  itemGrid.innerHTML = "";
  for (const it of data.items) {
    const card = document.createElement("article");
    card.className = "card";
    const title = it.name.replace(/_/g, " ");
    card.innerHTML = `
      <a href="${it.file}" target="_blank" rel="noopener"><img class="main-img" loading="lazy" src="${it.file}" alt="${title}"></a>
      <h3>${title}</h3>
      <p class="note"><code>items/${it.name}.png</code>${it.model ? " · есть 3D" : ""}</p>
      ${it.model ? '<button type="button" class="flip-btn" data-flip>🔄 Показать 3D-модель</button>' : ""}`;
    itemGrid.appendChild(card);
    if (it.model) addFlipBack(card, wrapFlip(card), it.model, title);
  }
})();
