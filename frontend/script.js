const $ = (id) => document.getElementById(id);
const COLORS = { Weak: "var(--weak)", Good: "var(--good)", Strong: "var(--strong)" };
const WIDTH = { Weak: "33%", Good: "66%", Strong: "100%" };

let timer = null;
let requestId = 0;

$("toggle").addEventListener("click", () => {
  const hidden = $("pw").type === "password";
  $("pw").type = hidden ? "text" : "password";
  $("toggle").textContent = hidden ? "Hide" : "Show";
});

// Auto-predict while typing (debounced)
$("pw").addEventListener("input", () => {
  clearTimeout(timer);
  const password = $("pw").value;
  if (!password) return reset();
  timer = setTimeout(() => predict(password), 250);
});

async function predict(password) {
  const id = ++requestId;
  try {
    const res = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ password }),
    });
    const data = await res.json();
    if (id !== requestId) return; // ignore outdated responses
    if (!res.ok) throw new Error(data.error || "Request failed.");
    render(data);
  } catch (err) {
    if (id !== requestId) return;
    reset();
    $("strength").textContent = "Cannot reach the backend";
    $("strength").style.color = "var(--weak)";
  }
}

function render(d) {
  const f = d.features;
  $("bar").style.width = WIDTH[d.strength];
  $("bar").style.background = COLORS[d.strength];
  $("strength").textContent = d.strength;
  $("strength").style.color = COLORS[d.strength];
  $("confidence").textContent = d.rule_based ? "Rule-based check" : `Confidence ${d.confidence.toFixed(1)}%`;
  $("s-length").textContent = f.length;
  $("s-lower").textContent = f.lowercase_count;
  $("s-upper").textContent = f.uppercase_count;
  $("s-digit").textContent = f.digit_count;
  $("s-special").textContent = f.special_count;
  $("stats").hidden = false;

  $("tips").innerHTML = d.suggestions.length
    ? d.suggestions.map((t) => `<li>${t}</li>`).join("")
    : "<li>Great! Your password has good complexity.</li>";
  $("tips-box").hidden = false;
}

function reset() {
  requestId++;
  $("bar").style.width = "0";
  $("strength").textContent = "";
  $("confidence").textContent = "";
  $("stats").hidden = true;
  $("tips-box").hidden = true;
}