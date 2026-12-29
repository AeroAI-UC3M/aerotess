/* The aircraft frames follow the light or dark theme of the page. */
(function () {
  "use strict";
  function theme() {
    var t = document.body.dataset.theme;
    if (t !== "light" && t !== "dark") {
      t = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    }
    return t;
  }
  function apply() {
    document.querySelectorAll("iframe[data-viewer]").forEach(function (f) {
      var want = f.dataset.viewer + "#embed&theme=" + theme();
      if (f.getAttribute("src") !== want) { f.setAttribute("src", want); }
    });
  }
  document.addEventListener("DOMContentLoaded", function () {
    apply();
    new MutationObserver(apply).observe(document.body, { attributes: true, attributeFilter: ["data-theme"] });
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", apply);
  });
})();
