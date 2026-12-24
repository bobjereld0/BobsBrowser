// Top-level frames only (all_frames defaults to false). The app answers each
// connection with the zoom level for this page's host, and sends a new one
// whenever the user changes it. "auto" means the user has not picked a level
// for this site, so a page that is still too wide is zoomed out until it fits.
const MIN_FIT_ZOOM = 0.5;

let current = null;
let timers = [];

function send(zoom) {
  browser.runtime.sendMessage({ type: "apply", zoom });
}

function overflow() {
  const root = document.documentElement;
  if (!root || !document.body || document.fullscreenElement) {
    return 1;
  }
  // Pages that hide sideways overflow (carousels and the like) do not need fitting.
  const hidden = element => ["hidden", "clip"].includes(getComputedStyle(element).overflowX);
  if (hidden(root) || hidden(document.body)) {
    return 1;
  }
  return root.scrollWidth / root.clientWidth;
}

function fit() {
  if (!current || !current.auto) {
    return;
  }
  const ratio = overflow();
  if (ratio > 1.04 && current.zoom > MIN_FIT_ZOOM) {
    current.zoom = Math.max(MIN_FIT_ZOOM, current.zoom / ratio);
    send(current.zoom);
  }
}

// Only a few checks after loading, so the page never keeps resizing while it is read.
function scheduleFit() {
  timers.forEach(clearTimeout);
  timers = [500, 2000].map(delay => setTimeout(fit, delay));
}

function connect() {
  const port = browser.runtime.connectNative("pageZoom");
  port.onMessage.addListener(message => {
    if (message.type !== "apply") {
      return;
    }
    current = { zoom: message.zoom, auto: message.auto };
    send(current.zoom);
    if (document.readyState === "complete") {
      scheduleFit();
    }
  });
}

connect();
window.addEventListener("load", scheduleFit);

// Ports are disconnected when a page enters the bfcache, so reconnect when it is restored.
window.addEventListener("pageshow", event => {
  if (event.persisted) {
    connect();
  }
});
