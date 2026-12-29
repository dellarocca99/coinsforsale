// i18n.js — Fedix Coins translations
(function () {

  const T = {
    es: {
      tagline:              "Piezas Numismáticas de Calidad",
      nav_coins:            "Monedas",
      nav_about:            "Nosotros",
      nav_returns:          "Devoluciones",
      search_placeholder:   "Buscar por título, país o año…",
      all_countries:        "Todos los países",
      all_regions:          "Todas las regiones",
      all_denominations:    "Todas las denominaciones",
      all_grades:           "Todos los grados",
      sort_label:           "Ordenar…",
      sort_featured:        "Destacadas",
      sort_price_asc:       "Precio: menor → mayor",
      sort_price_desc:      "Precio: mayor → menor",
      sort_year_asc:        "Año: más antiguo",
      sort_year_desc:       "Año: más reciente",
      n_items_one:          "1 artículo",
      n_items_other:        "{n} artículos",
      no_results:           "Sin resultados",
      no_results_hint:      "Intentá ajustar la búsqueda o los filtros",
      back:                 "Volver",
      label_grade:          "Estado",
      label_country:        "País",
      label_region:         "Región",
      label_year:           "Año",
      label_denomination:   "Denominación",
      label_mint:           "Ceca",
      label_editorial:      "Editorial",
      label_weight:         "Peso",
      label_diameter:       "Diámetro",
      label_composition:    "Composición",
      label_reference:      "Referencia",
      label_mintage:        "Tirada",
      label_variety:        "Variante",
      whatsapp_btn:         "Consultar por WhatsApp",
      about_title:          "Sobre Nosotros",
      about_body:           "Somos un emprendimiento numismático con sede en Mar del Plata, Argentina. Iniciamos nuestras actividades en 2020 y vendemos piezas a todo el país.\nRealizamos envíos a todo el país, principalmente a través de Andreani, aunque también trabajamos con otros servicios de mensajería según las necesidades de cada operación.\nNos especializamos en monedas de Estados Unidos, Argentina y Uruguay.",
      stat_founded:         "Fundada en 2020",
      stat_location:        "Mar del Plata, Argentina",
      stat_shipping:        "Envíos a todo el país",
      stat_specialty:       "USA · Argentina · Uruguay",
      per_page_label:       "Por página",
      footer_contact_label: "Contacto",
      footer_rights:        "© 2026 Fedix Coins. Todos los derechos reservados.",
      nav_books:            "Álbumes y Catálogos",
      all_book_types:       "Todos los tipos",
      book_type_album:      "Álbum",
      book_type_catalog:    "Catálogo",
      sold_badge:           "Vendido",
      sold_notice:          "Este artículo ya no está disponible.",
      sold_on:              "Vendido el",
      new_badge:            "Nuevo",
      monedar_kicker:       "Nuestra app",
      monedar_title:        "¿Qué años te faltan?",
      monedar_text:         "Marcá las monedas argentinas que tenés, de 1881 a hoy, y mirá al instante cuáles te faltan de cada serie.",
      monedar_free:         "Descarga gratuita",
      monedar_alt_ios:      "Descárgalo en el App Store",
      monedar_alt_play:     "Descargar en Google Play",
    },
    en: {
      tagline:              "Premium Numismatic Pieces",
      nav_coins:            "Coins",
      nav_about:            "About Us",
      nav_returns:          "Returns",
      search_placeholder:   "Search by title, country or year…",
      all_countries:        "All Countries",
      all_regions:          "All Regions",
      all_denominations:    "All Denominations",
      all_grades:           "All Grades",
      sort_label:           "Sort by…",
      sort_featured:        "Featured",
      sort_price_asc:       "Price: low → high",
      sort_price_desc:      "Price: high → low",
      sort_year_asc:        "Year: oldest first",
      sort_year_desc:       "Year: newest first",
      n_items_one:          "1 item",
      n_items_other:        "{n} items",
      no_results:           "No coins found",
      no_results_hint:      "Try adjusting your search or filters",
      back:                 "Back",
      label_grade:          "Grade",
      label_country:        "Country",
      label_region:         "Region",
      label_year:           "Year",
      label_denomination:   "Denomination",
      label_mint:           "Mint",
      label_editorial:      "Editorial",
      label_weight:         "Weight",
      label_diameter:       "Diameter",
      label_composition:    "Composition",
      label_reference:      "Reference",
      label_mintage:        "Mintage",
      label_variety:        "Variety",
      whatsapp_btn:         "Contact via WhatsApp",
      about_title:          "About Us",
      about_body:           "We are a numismatic business based in Mar del Plata. We began operations in 2020 and sell pieces nationwide across Argentina.\nWe ship throughout the country, primarily via Andreani, although we also work with other courier services depending on the needs of each transaction.\nWe specialize in coins from United States, Argentina, and Uruguay.",
      stat_founded:         "Founded in 2020",
      stat_location:        "Mar del Plata, Argentina",
      stat_shipping:        "Ships nationwide",
      stat_specialty:       "USA · Argentina · Uruguay",
      per_page_label:       "Per page",
      footer_contact_label: "Contact",
      footer_rights:        "© 2026 Fedix Coins. All rights reserved.",
      nav_books:            "Albums & Catalogs",
      all_book_types:       "All types",
      book_type_album:      "Album",
      book_type_catalog:    "Catalog",
      sold_badge:           "Sold",
      sold_notice:          "This item is no longer available.",
      sold_on:              "Sold on",
      new_badge:            "New",
      monedar_kicker:       "Our app",
      monedar_title:        "Which years are you missing?",
      monedar_text:         "Mark the Argentine coins you own, from 1881 to today, and see at a glance which ones each series is missing. App in Spanish.",
      monedar_free:         "Free download",
      monedar_alt_ios:      "Download on the App Store",
      monedar_alt_play:     "Get it on Google Play",
    },
  };

  window.getLang = () => localStorage.getItem("fedix_lang") || "es";

  window.setLang = (lang) => {
    localStorage.setItem("fedix_lang", lang);
    document.dispatchEvent(new Event("langchange"));
  };

  window.t = (key) => {
    const lang = window.getLang();
    return T[lang]?.[key] ?? T.es?.[key] ?? key;
  };

  window.nItems = (n) =>
    n === 1
      ? window.t("n_items_one")
      : window.t("n_items_other").replace("{n}", n);

  // Returns the item's display title.
  // Falls back to "denomination year" when the title field is absent.
  window.getItemTitle = (item) =>
    item.title || (item.denomination ? `${item.denomination} ${item.year}` : String(item.year));

  // Escapes a value for use inside a double-quoted HTML attribute.
  window.escAttr = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/'/g, "&#39;")
      .replace(/</g, "&lt;").replace(/>/g, "&gt;");

  window.waMessage = (title, country, link) => {
    const lang         = window.getLang();
    const countryLabel = T[lang]?.label_country ?? T.es.label_country;
    const intro        = lang === "en"
      ? "Hello, I'm interested in this item:"
      : "Hola! Me interesa este artículo:";
    return `${intro}\n\n${title}\n${countryLabel}: ${country}\n\n${link}`;
  };

  // Aviso de la app MonedAR (home y fichas de monedas argentinas).
  window.monedarHtml = () => `
  <div class="monedar-body">
    <p class="monedar-brand"><img src="images/monedar.svg" width="36" height="36" alt=""><span>MonedAR</span><small>${window.t("monedar_kicker")}</small></p>
    <p class="monedar-title">${window.t("monedar_title")}</p>
    <p class="monedar-text">${window.t("monedar_text")}</p>
    <p class="monedar-links">
      <a class="monedar-badge" href="https://apps.apple.com/ar/app/monedar-monedas-argentinas/id6845100047" target="_blank" rel="noopener"><img src="images/appstore-${window.getLang()}.svg" width="120" height="40" alt="${window.t("monedar_alt_ios")}"></a>
      <a class="monedar-badge" href="https://play.google.com/store/apps/details?id=com.monedar.app" target="_blank" rel="noopener"><img src="images/googleplay-${window.getLang()}.png" width="134" height="40" alt="${window.t("monedar_alt_play")}"></a>
      <span class="monedar-free">${window.t("monedar_free")}</span>
    </p>
  </div>
  <div class="monedar-phone" aria-hidden="true"><img src="images/monedar-app.webp" width="520" height="1100" alt="" loading="lazy"></div>`;

})();

// ── Image extension fallback ──────────────────────────────
// When an image fails to load, retries with alternative extensions
// in the order defined below, skipping whichever were already tried.
// Handles both extension-type differences (.jpg / .jpeg / .png) and
// case sensitivity on GitHub Pages (Linux): "coin.JPG" ≠ "coin.jpg".
(function () {
  const EXTS = [".jpg", ".JPG", ".jpeg", ".JPEG", ".png", ".PNG"];

  // Returns [basePath, matchedExt] by checking known extensions.
  function splitExt(src) {
    for (const ext of EXTS) {
      if (src.endsWith(ext)) return [src.slice(0, -ext.length), ext];
    }
    return [src, ""];
  }

  document.addEventListener("error", function (e) {
    const img = e.target;
    if (img.tagName !== "IMG") return;

    const src = img.getAttribute("src") || "";
    const [base, currentExt] = splitExt(src);
    if (!base || !currentExt) return; // no recognised extension — nothing to try

    // Build the set of already-tried extensions for this element.
    // The list belongs to one base path: <img> elements are reused (carousel,
    // gallery, lightbox), so reset it whenever the base changes. Otherwise the
    // previous image's exhausted list makes the new one skip the extension it
    // actually needs, and it stays broken.
    const sameBase = img.dataset.extsBase === base;
    const tried = sameBase && img.dataset.extsTried
      ? img.dataset.extsTried.split(",")
      : [currentExt];

    const next = EXTS.find(x => !tried.includes(x));
    if (!next) return; // all extensions exhausted — fail gracefully

    tried.push(next);
    img.dataset.extsBase  = base;
    img.dataset.extsTried = tried.join(",");
    img.src = base + next;
  }, true); // capture phase — "error" does not bubble
})();
