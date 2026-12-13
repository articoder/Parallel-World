// Changes the language of the bilingual offline copy of Reading Bench within one page. Opening another
// page would reset the zoom the reader has set in the browser, so the page keeps its document and swaps
// what it shows. Each language's page body waits in a <template>, and the build wraps each language's copy
// of the page script in a function, so the two copies can both load without their top-level names clashing.
// A language other than the first is named in the address as ?lang=, so a reload shows the same language.
(() => {
  const templates = new Map([...document.querySelectorAll("template[data-lang]")]
    .map(template => [template.dataset.lang, template]));
  const first = templates.keys().next().value;
  const languages = window.readingBenchLanguages = {apps: {}, place: null, stop: null, switchTo};
  const snapshots = {};
  const loading = {};
  let shown = [];
  let switching = false;

  // Loads a language's data file and page script once. Each data file sets window.readingBenchSnapshot,
  // so the data of each language is kept here for the next time that language starts.
  function load(lang) {
    loading[lang] ??= new Promise((resolve, reject) => {
      const {snapshot, script} = templates.get(lang).dataset;
      const [data, code] = [snapshot, script].map(src =>
        Object.assign(document.createElement("script"), {src, async: false}));
      data.onload = () => { snapshots[lang] = window.readingBenchSnapshot; };
      code.onload = resolve;
      for (const element of [data, code]) {
        element.onerror = () => reject(new Error(`${element.getAttribute("src")} could not be loaded.`));
      }
      document.head.append(data, code);
    }).catch(error => {
      delete loading[lang];
      throw error;
    });
    return loading[lang];
  }

  // Puts a language's page body on show in place of the one shown before.
  function mount(lang) {
    const template = templates.get(lang);
    for (const node of shown) node.remove();
    const body = template.content.cloneNode(true);
    shown = [...body.childNodes];
    document.body.prepend(body);
    document.documentElement.lang = template.dataset.htmlLang;
    document.title = template.dataset.title;
  }

  // Starts a language's copy of the page script. The script reads the data and the reader's place as it
  // starts, so both are set just for that moment.
  function run(lang, place = null) {
    window.readingBenchSnapshot = snapshots[lang];
    languages.place = place;
    try {
      languages.apps[lang]();
    } finally {
      languages.place = null;
    }
  }

  function remember(lang) {
    try {
      const address = new URL(location.href);
      if (lang === first) address.searchParams.delete("lang");
      else address.searchParams.set("lang", lang);
      history.replaceState(history.state, "", address);
    } catch {}
  }

  function report(error) {
    const notice = document.getElementById("notice");
    if (notice) notice.textContent = error.message;
  }

  // The page on show stays until the other language has loaded, then the swap happens at once. The new
  // copy starts at the top of the page and scrolls to the reader's place itself.
  async function switchTo(lang, place) {
    if (switching || !templates.has(lang)) return;
    switching = true;
    try {
      await load(lang);
      const focused = document.activeElement?.classList.contains("lang-switch");
      languages.stop?.();
      languages.stop = null;
      mount(lang);
      window.scrollTo({top: 0, behavior: "instant"});
      remember(lang);
      run(lang, place);
      if (focused) document.querySelector(".lang-switch")?.focus();
    } catch (error) {
      report(error);
    } finally {
      switching = false;
    }
  }

  const asked = new URLSearchParams(location.search).get("lang");
  const lang = templates.has(asked) ? asked : first;
  mount(lang);
  load(lang).then(() => run(lang)).catch(report);
})();
