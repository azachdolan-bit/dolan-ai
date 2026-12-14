const KEY = "bookclub.v1";
function mergeState(a, b) { return (a.at || 0) >= (b.at || 0) ? a : b; }
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");
