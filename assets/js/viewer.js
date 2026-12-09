// RUKUS website: full-size image viewer for links marked data-viewer.
// Without JavaScript those links simply open the full-size image.
(function () {
  "use strict";

  var links = Array.prototype.slice.call(document.querySelectorAll("a[data-viewer]"));
  if (!links.length || typeof HTMLDialogElement === "undefined") return;

  var dialog = document.createElement("dialog");
  dialog.className = "viewer";
  dialog.setAttribute("aria-label", "Image viewer");
  dialog.innerHTML =
    '<div class="viewer__frame">' +
    '  <img class="viewer__image" alt="">' +
    '  <div class="viewer__bar">' +
    '    <p class="viewer__caption" aria-live="polite"></p>' +
    '    <p class="viewer__count"></p>' +
    '    <div class="viewer__controls">' +
    '      <button type="button" class="viewer__button" data-step="-1">Previous</button>' +
    '      <button type="button" class="viewer__button" data-step="1">Next</button>' +
    '      <button type="button" class="viewer__button viewer__close">Close</button>' +
    '    </div>' +
    '  </div>' +
    '</div>';
  document.body.appendChild(dialog);

  var image = dialog.querySelector(".viewer__image");
  var caption = dialog.querySelector(".viewer__caption");
  var count = dialog.querySelector(".viewer__count");
  var stepButtons = dialog.querySelectorAll("[data-step]");
  var index = 0;
  var opener = null;

  function show(i) {
    index = (i + links.length) % links.length;
    var link = links[index];
    var thumb = link.querySelector("img");
    image.src = link.getAttribute("href");
    image.alt = thumb ? thumb.alt : "";
    caption.textContent = link.getAttribute("data-caption") || "";
    count.textContent = links.length > 1 ? (index + 1) + " of " + links.length : "";
  }

  function open(i, from) {
    opener = from;
    show(i);
    Array.prototype.forEach.call(stepButtons, function (b) { b.hidden = links.length < 2; });
    dialog.showModal();
    dialog.querySelector(".viewer__close").focus();
  }

  links.forEach(function (link, i) {
    link.addEventListener("click", function (event) {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      open(i, link);
    });
  });

  dialog.addEventListener("click", function (event) {
    var step = event.target.getAttribute && event.target.getAttribute("data-step");
    if (step) show(index + Number(step));
    else if (event.target.classList.contains("viewer__close") || event.target === dialog) dialog.close();
  });

  dialog.addEventListener("keydown", function (event) {
    if (event.key === "ArrowRight") { show(index + 1); event.preventDefault(); }
    if (event.key === "ArrowLeft") { show(index - 1); event.preventDefault(); }
  });

  dialog.addEventListener("close", function () {
    image.removeAttribute("src");
    if (opener) opener.focus();
  });
})();
