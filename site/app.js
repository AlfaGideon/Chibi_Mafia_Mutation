(async function () {
  const NAMES = {
    don: "Дон", mafia: "Мафия", civilian: "Мирный", sheriff: "Шериф",
    doctor: "Доктор", mutant: "Мутант", terrorist: "Террорист",
    werewolf_human: "Оборотень · человек", werewolf_beast: "Оборотень · зверь",
    night_butterfly: "Ночная бабочка", night_butterfly_bunny: "Ночная бабочка · кролик"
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
      <p class="note">slug: <code>${ch.slug}</code> · ${Object.keys(views).length} вида</p>
      <div class="views">${viewsHtml}</div>`;
    charGrid.appendChild(card);
  }

  const itemGrid = document.getElementById("itemGrid");
  itemGrid.innerHTML = "";
  for (const it of data.items) {
    const card = document.createElement("article");
    card.className = "card";
    card.innerHTML = `
      <a href="${it.file}" target="_blank" rel="noopener"><img class="main-img" loading="lazy" src="${it.file}" alt="${it.name}"></a>
      <h3>${it.name.replace(/_/g, " ")}</h3>
      <p class="note"><code>items/${it.name}.png</code></p>`;
    itemGrid.appendChild(card);
  }
})();
