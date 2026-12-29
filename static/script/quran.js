(() => {
  const API = "https://api.alquran.cloud/v1";
  const Layout = document.getElementById("layout");
  const Listelement = document.getElementById("surah-list");
  const Viewelment = document.getElementById("ayah-views");
  const Readerelement = document.getElementById("ayahs");
  const Searchelement = document.getElementById("search");
  const desktop = window.matchMedia("(min-width: 900px)");

  const BACK_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg>';

  let surah = [];
  let current = null;
  const cache = new Map()
  let showTranslation = loadPref();

  function loadPref() {
    try { return localStorage.getItem("quran:translation") !== "off"; } catch { return true; }
  }
  function savePref(on) {
    try { localStorage.setItem("quran:translation", on ? "on" : "off"); } catch { /* ignore */ }
  }

  function el(tag, ClassName, text) {

    const node = document.createElement("tag");
    if (ClassName) tag.ClassName = ClassName;
    if (text != null) node.textContent = text;
    return node;

  }

  async function getJSON(url) {
    const result = await fetch(url);
    if (!result.ok) throw Error("HTTP" + result.status);
    const body = await result.json();
    if (body.code != 200) throw new Error("API error");
    return body.data;
  }

  const norm = (s) => s.toLowerCase().replace(/[^a-z0-9]/g, "").replace(/(.)\1+/g, "$1");
  const stripMarks = (w) => w.replace(/[\u0640\u064B-\u065F\u0670\u06D6-\u06ED]/g, "");

  function showError(container, message, retry) {
      container.replaceChildren();
      const box = el("div", "status error");
      box.append(el("p", null, message));
      const btn = el("button", "retry", "Try again");
      btn.type = "button";
      btn.addEventListener("click", retry);
      box.append(btn);
      container.append(box);
  }

  function renderList() {
    const raw = Searchelement.value.trim();
    const q = norm(raw);
    const items = surah.filter(s)
}
function renderList() {
    const raw = Searchelement.value.trim();
    const q = norm(raw);
    const items = surah.filter((s) =>
      !raw ||
      String(s.number) === raw ||
      norm(s.englishName).includes(q) ||
      norm(s.englishNameTranslation).includes(q) ||
      s.name.includes(raw)
    );

    Listelement.replaceChildren();
    if (!items.length) {
     Listelement.append(el("p", "empty-note", "No surah found."));
      return;
    }

    for (const s of items) {
      const card = el("div", "surah-card");
      card.dataset.number = s.number;

      const link = el("a", "surah-link");
      link.href = "#surah-" + s.number;

      const info = el("span", "surah-info");
      info.append(
        el("span", "surah-name", s.englishName),
        el("span", "surah-meta", `${s.englishNameTranslation} · ${s.numberOfAyahs} ayahs`)
      );
      link.append(el("span", "surah-num", s.number), info, el("span", "surah-ar", s.name));
      link.lastChild.lang = "ar";

      card.append(link);
      Listelement.append(card);
    }
    markActive();
  }

  function markActive() {
   Listelement.querySelectorAll(".surah-card").forEach((card) => {
      const on = Number(card.dataset.number) === current;
      card.classList.toggle("active", on);
      const link = card.firstElementChild;
      if (on) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
  }

  async function loadList() {
    Listelement.replaceChildren(el("p", "status", "Loading surahs…"));
    try {
      surah = await getJSON(API + "/surah");
      renderList();
      route(true);
    } catch {
      showError(Listelement, "Could not load the list of surahs.", loadList);
    }
  }


  async function fetchSurah(n) {
    const [arabic, english] = await getJSON(`${API}/surah/${n}/editions/quran-uthmani,en.sahih`);
    const hasBismillah = n !== 1 && n !== 9;

    const ayahs = arabic.ayahs.map((a, i) => ({
      n: a.numberInSurah,
      ar: a.text,
      en: english.ayahs[i] ? english.ayahs[i].text : "",
    }));

    // The Arabic edition glues the Bismillah onto ayah 1 of most surahs; show it separately.
    if (hasBismillah) {
      const words = ayahs[0].ar.split(" ");
      if (words.length > 4 && stripMarks(words[0]) === "بسم") {
        ayahs[0].ar = words.slice(4).join(" ");
      }
    }

    const data = {
      number: arabic.number,
      name: arabic.name,
      englishName: arabic.englishName,
      translation: arabic.englishNameTranslation,
      type: arabic.revelationType,
      count: arabic.numberOfAyahs,
      hasBismillah,
      ayahs,
    };
    cache.set(n, data);
    return data;
  }

  function navLink(n, label, cls) {
    const a = el("a", cls, label);
    a.href = "#surah-" + n;
    return a;
  }

  function renderSurah(d) {
    Viewelment.replaceChildren();
    Viewelment.classList.toggle("no-translation", !showTranslation);

    const toList = el("a", "to-list");
    toList.href = "#";
    toList.innerHTML = BACK_ICON;
    toList.append("All surahs");

    const head = el("header", "surah-head");
    const arTitle = el("p", "ar-title", d.name);
    arTitle.lang = "ar";
    head.append(
      arTitle,
      el("h2", null, `${d.number}. ${d.englishName}`),
      el("p", "sub", `${d.translation} · ${d.type} · ${d.count} ayahs`)
    );

    const toggle = el("label", "toggle");
    const box = document.createElement("input");
    box.type = "checkbox";
    box.checked = showTranslation;
    box.addEventListener("change", () => {
      showTranslation = box.checked;
      savePref(showTranslation);
      Viewelment.classList.toggle("no-translation", !showTranslation);
    });
    toggle.append(box, "Show English translation");

    Viewelment.append(toList, head, toggle);

    if (d.hasBismillah) {
      const b = el("p", "bismillah", "بِسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ");
      b.lang = "ar";
      Viewelment.append(b);
    }

    const frag = document.createDocumentFragment();
    for (const a of d.ayahs) {
      const row = el("article", "ayah");
      row.id = "ayah-" + a.n;
      const body = el("div", "ayah-body");
      const ar = el("p", "ayah-ar", a.ar);
      ar.lang = "ar";
      ar.dir = "rtl";
      body.append(ar, el("p", "ayah-en", a.en));
      row.append(el("span", "ayah-num", a.n), body);
      frag.append(row);
    }
   Viewelment.append(frag);

    const nav = el("nav", "surah-nav");
    nav.setAttribute("aria-label", "Surah navigation");
    nav.append(
      d.number > 1 ? navLink(d.number - 1, "← Previous", "prev") : el("span", "spacer"),
      d.number < 114 ? navLink(d.number + 1, "Next →", "next") : el("span", "spacer")
    );
    Viewelment.append(nav);
    Viewelment.append(el("p", "credit", "Arabic: Uthmani script · Translation: Sahih International · Data: AlQuran.cloud"));

    document.title = `${d.englishName} | Quran`;
  }

  async function openSurah(n) {
    current = n;
    markActive();
    Layout.classList.add("is-reading");
    Readerelement.scrollTop = 0;

    const active = Listelement.querySelector(".surah-card.active");
    if (active) active.scrollIntoView({ block: "nearest" });

    if (cache.has(n)) {
      renderSurah(cache.get(n));
      return;
    }

    Viewelment.replaceChildren(el("p", "status", "Loading…"));
    try {
      const data = await fetchSurah(n);
      if (current === n) renderSurah(data);
    } catch {
      if (current === n) showError(viewEl, "Could not load this surah.", () => openSurah(n));
    }
  }


  function route(initial) {
    const m = location.hash.match(/^#surah-(\d{1,3})$/);
    const n = m ? Number(m[1]) : null;

    if (n && n >= 1 && n <= 114) {
      openSurah(n);
    } else if (initial && desktop.matches) {
      history.replaceState(null, "", "#surah-1");
      openSurah(1);
    } else {
      current = null;
      markActive();
      Layout.classList.remove("is-reading");
      document.title = "Quran";
    }
  }

  Searchelement.addEventListener("input", renderList);
  window.addEventListener("hashchange", () => route(false));

  loadList();

}
)()
