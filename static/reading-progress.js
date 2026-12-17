(function () {
  const article = document.querySelector("main article[data-word-count]");
  if (!article) return;

  const total = parseInt(article.dataset.wordCount, 10);
  if (!total || total <= 0) return;

  const wordsPerPage =
    parseInt(article.dataset.a5WordsPerPage, 10) || 300;
  const totalPages = Math.max(1, Math.ceil(total / wordsPerPage));

  const bar = document.querySelector(".reading-progress");
  const fill = bar?.querySelector(".reading-progress__fill");
  const text = bar?.querySelector(".reading-progress__text");
  if (!bar || !fill || !text) return;

  bar.hidden = false;

  function formatWords(n) {
    return n.toLocaleString("bg-BG");
  }

  function progress() {
    const rect = article.getBoundingClientRect();
    const top = window.scrollY + rect.top;
    const height = article.offsetHeight;
    if (height <= 0) return 0;
    const viewportBottom = window.scrollY + window.innerHeight;
    const readPx = viewportBottom - top;
    return Math.min(1, Math.max(0, readPx / height));
  }

  function currentPage(wordsRead) {
    if (wordsRead <= 0) return 1;
    return Math.min(totalPages, Math.floor(wordsRead / wordsPerPage) + 1);
  }

  function update() {
    const p = progress();
    const wordsRead = Math.min(total, Math.round(p * total));
    const pct = Math.round(p * 100);
    const page = currentPage(wordsRead);
    fill.style.width = pct + "%";
    text.textContent =
      formatWords(wordsRead) +
      " / " +
      formatWords(total) +
      " думи · A5 стр. " +
      page +
      " / " +
      totalPages +
      " · " +
      pct +
      "%";
    bar.setAttribute("aria-valuenow", String(pct));
    bar.setAttribute(
      "aria-valuetext",
      "Страница " + page + " от " + totalPages + ", " + pct + " процента"
    );
  }

  let ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      update();
      ticking = false;
    });
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll, { passive: true });
  update();
})();
