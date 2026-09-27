// Kevyt koko ruudun katselin. Ilman JavaScriptia linkki avaa suuren kuvan suoraan.
(function () {
  const dialog = document.getElementById("katselin");
  if (!dialog || !dialog.showModal) return;
  const img = dialog.querySelector("img");
  const text = dialog.querySelector(".teksti");
  const original = dialog.querySelector(".alkuperainen");
  const links = Array.from(document.querySelectorAll("a.kuva"));
  let current = -1;

  function show(i) {
    current = (i + links.length) % links.length;
    const a = links[current];
    img.src = a.getAttribute("href");
    img.alt = a.querySelector("img").alt;
    text.textContent = a.dataset.caption;
    original.href = a.dataset.original;
  }

  links.forEach((a, i) => {
    a.addEventListener("click", (ev) => {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
      ev.preventDefault();
      show(i);
      dialog.showModal();
    });
  });

  dialog.querySelectorAll("[data-suunta]").forEach((b) =>
    b.addEventListener("click", () => show(current + Number(b.dataset.suunta)))
  );
  dialog.querySelector(".sulje").addEventListener("click", () => dialog.close());
  img.addEventListener("click", () => dialog.close());
  dialog.addEventListener("close", () => img.removeAttribute("src"));
  document.addEventListener("keydown", (ev) => {
    if (!dialog.open) return;
    if (ev.key === "ArrowRight") show(current + 1);
    if (ev.key === "ArrowLeft") show(current - 1);
  });
})();
