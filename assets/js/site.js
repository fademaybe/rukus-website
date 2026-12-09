// RUKUS website: mobile navigation and image fade-in. No dependencies.
// Everything here is an enhancement: without JavaScript the navigation wraps and images show at once.
(function () {
  "use strict";

  var root = document.documentElement;
  root.classList.add("js");

  // ------------------------------------------------------------ navigation
  var toggle = document.querySelector(".site-header__toggle");
  var nav = document.getElementById("site-nav");

  function setOpen(open) {
    toggle.setAttribute("aria-expanded", String(open));
    toggle.textContent = open ? "Close" : "Menu";
    root.classList.toggle("nav-open", open);
  }

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        toggle.focus();
      }
    });
    document.addEventListener("click", function (event) {
      if (toggle.getAttribute("aria-expanded") === "true" &&
          !nav.contains(event.target) && !toggle.contains(event.target)) {
        setOpen(false);
      }
    });
    var wide = window.matchMedia("(min-width: 760px)");
    var onWide = function (event) { if (event.matches) setOpen(false); };
    if (wide.addEventListener) wide.addEventListener("change", onWide);
  }

  // ------------------------------------------------------------ image fade-in
  if (window.matchMedia("(prefers-reduced-motion: no-preference)").matches) {
    var images = document.querySelectorAll('.figure img[loading="lazy"]');
    var reveal = function (img) { img.classList.add("is-loaded"); };
    root.classList.add("js-reveal");
    Array.prototype.forEach.call(images, function (img) {
      if (img.complete && img.naturalWidth > 0) {
        reveal(img);
      } else {
        img.addEventListener("load", function () { reveal(img); }, { once: true });
        img.addEventListener("error", function () { reveal(img); }, { once: true });
      }
    });
    // Never leave an image hidden, whatever happens to its load event.
    window.setTimeout(function () { Array.prototype.forEach.call(images, reveal); }, 3000);
  }
})();
