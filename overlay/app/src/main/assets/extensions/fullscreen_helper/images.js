// A button on photos that opens them fullscreen, where the toolbar offers the 360 / 3D viewer.
let target = null;
let button = null;
let shown = null;
let restore = null;

const bigEnough = element => {
  const box = element.getBoundingClientRect();
  return box.width >= 150 && box.height >= 100;
};

// The photo under the pointer, even when a link or caption layer covers it.
const imageAt = (x, y) => {
  for (const element of document.elementsFromPoint(x, y)) {
    if (!bigEnough(element)) continue;
    if (element.tagName === "IMG") return element;
    const match = /^url\("(.+)"\)$/.exec(getComputedStyle(element).backgroundImage);
    if (match) return element;
  }
  return null;
};

const hide = () => {
  if (button) button.remove();
  target = null;
};

const show = element => {
  if (!button) {
    button = document.createElement("button");
    button.textContent = "View in 360 / 3D";
    button.style.cssText = "all:initial;position:fixed;z-index:2147483647;padding:10px 16px;border-radius:8px;" +
        "background:#000;color:#fff;border:2px solid #fff;font:bold 16px sans-serif;cursor:pointer;";
  }
  target = element;
  const box = element.getBoundingClientRect();
  button.style.left = Math.max(box.left, 0) + 8 + "px";
  button.style.top = Math.max(box.top, 0) + 8 + "px";
  document.documentElement.appendChild(button);
};

// Panoramas are stretched to fill the screen so the viewer can wrap them; ordinary photos keep their shape.
const fill = image => {
  const ratio = image.naturalWidth / image.naturalHeight;
  const panorama = [1, 2, 4].some(value => Math.abs(ratio - value) < value * 0.06);
  image.style.setProperty("object-fit", panorama ? "fill" : "contain", "important");
};

const open = () => {
  let image = target;
  if (!image) return;
  let temporary = false;
  if (image.tagName !== "IMG") {
    const match = /^url\("(.+)"\)$/.exec(getComputedStyle(image).backgroundImage);
    if (!match) return;
    image = document.createElement("img");
    image.src = match[1];
    temporary = true;
    document.documentElement.appendChild(image);
  }
  const style = image.getAttribute("style");
  restore = () => {
    if (temporary) image.remove();
    else if (style === null) image.removeAttribute("style");
    else image.setAttribute("style", style);
    restore = null;
  };
  shown = image;
  if (image.complete) fill(image);
  else image.addEventListener("load", () => fill(image), { once: true });
  hide();
  image.requestFullscreen().catch(() => restore && restore());
};

// Registered at document_start on window, so these run before the page's own handlers.
for (const type of ["pointerdown", "mousedown", "pointerup", "mouseup", "click"]) {
  window.addEventListener(type, event => {
    if (!button || event.target !== button) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (type === "click") open();
  }, true);
}

window.addEventListener("mousemove", event => {
  if (document.fullscreenElement || (button && event.target === button)) return;
  const image = imageAt(event.clientX, event.clientY);
  if (image) show(image);
  else hide();
}, true);

document.addEventListener("scroll", hide, true);

document.addEventListener("fullscreenchange", () => {
  if (!document.fullscreenElement && restore && shown) restore();
});

// An image opened on its own gets the button straight away.
window.addEventListener("load", () => {
  if (document.contentType.startsWith("image/")) {
    const image = document.querySelector("img");
    if (image) show(image);
  }
});
