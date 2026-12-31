/* Filter for the parameter browser. The page is complete without it. */
(function () {
  "use strict";
  function start() {
    var root = document.querySelector(".atp");
    var form = root && root.querySelector(".atp-controls");
    if (!form) { return; }
    var query = root.querySelector("#atp-q"), count = root.querySelector("#atp-count"), empty = root.querySelector("#atp-empty");
    var sections = Array.prototype.map.call(root.querySelectorAll(".atp-c"), function (box) {
      return {
        box: box,
        entries: Array.prototype.map.call(box.querySelectorAll(".atp-p"), function (el) {
          var text = el.id + " " + el.querySelector(".atp-desc").textContent;
          var first = el.querySelector("dd");
          if (first) { text += " " + first.textContent; }
          el.querySelectorAll(".atp-src").forEach(function (s) { text += " " + s.textContent; });
          return { el: el, text: text.toLowerCase(), status: el.dataset.s, err: "err" in el.dataset, changed: "changed" in el.dataset, nosrc: "nosrc" in el.dataset };
        })
      };
    });
    var states = ["input", "calc", "fixed", "start", "unused"], total = root.dataset.total;

    function filter() {
      var words = query.value.toLowerCase().split(/\s+/).filter(Boolean), shown = 0;
      var wanted = states.filter(function (s) { return form.elements[s].checked; });
      sections.forEach(function (s) {
        var here = 0;
        s.entries.forEach(function (e) {
          var ok = (!wanted.length || wanted.indexOf(e.status) >= 0) && (!form.elements.err.checked || e.err) &&
            (!form.elements.changed.checked || e.changed) &&
            (!form.elements.nosrc.checked || e.nosrc) && words.every(function (w) { return e.text.indexOf(w) >= 0; });
          e.el.hidden = !ok;
          if (ok) { here += 1; }
        });
        s.box.hidden = !here;
        shown += here;
      });
      count.textContent = shown + " of " + total + " parameters";
      empty.hidden = shown > 0;
    }

    function openHash() {
      var name;
      try { name = decodeURIComponent(location.hash.slice(1)); } catch (e) { return; }
      var target = name && document.getElementById(name);
      if (!target || !root.contains(target)) { return; }
      var hiddenBy = target.closest("[hidden]");
      if (hiddenBy) { form.reset(); filter(); }
      if (target.matches(".atp-p")) { target.open = true; }
      target.scrollIntoView({ behavior: "instant" });              /* the theme scrolls smoothly: too slow on this long page */
    }

    form.hidden = false;
    form.addEventListener("submit", function (e) { e.preventDefault(); });
    form.addEventListener("input", filter);
    form.addEventListener("reset", function () { setTimeout(filter, 0); });
    form.addEventListener("click", function (e) {
      var what = e.target.dataset && e.target.dataset.do;
      if (!what) { return; }
      root.querySelectorAll(".atp-p").forEach(function (el) {
        if (what === "close" || !el.hidden && !el.parentNode.hidden) { el.open = what === "open"; }
      });
    });
    window.addEventListener("hashchange", openHash);
    /* A click on a link to the current hash does not change it: open the entry again. */
    root.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest('a[href^="#"]');
      if (a && a.getAttribute("href") === location.hash) { setTimeout(openHash, 0); }
    });
    filter();
    openHash();
  }
  if (document.readyState === "loading") { document.addEventListener("DOMContentLoaded", start); } else { start(); }
}());
