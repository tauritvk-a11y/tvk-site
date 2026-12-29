/* Top menu: solid background after scrolling, and the phone drop-down. */
(function () {
  var n = document.querySelector(".tnav");
  if (!n) return;
  var b = n.querySelector(".burger");
  var f = function () { n.classList.toggle("solid", window.scrollY > 30 || n.classList.contains("open")); };
  window.addEventListener("scroll", f, { passive: true });
  f();
  b.addEventListener("click", function () { var o = n.classList.toggle("open"); b.setAttribute("aria-expanded", o); f(); });
  [].forEach.call(n.querySelectorAll(".tdrop a"), function (a) { a.addEventListener("click", function () { n.classList.remove("open"); b.setAttribute("aria-expanded", false); f(); }); });
})();
