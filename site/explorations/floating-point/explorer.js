import { GAP_EXPONENTS, COMPARE_SPAN, MIN_SPAN, MAX_SPAN, axisTicks, bounds, coordinate, gapPosition, nearestVisible, pan, resize, visibleValues, viewport } from "./line.js";
import { adjacent, decode, display, exactDecimal, gap, hex, midpointDecimal, toggle } from "./model.js";

const el = id => document.getElementById(id);
const fields = [
  {name:"Sign", label:"Sign", key:"sign", high:15, low:15},
  {name:"Exponent", label:"Exponent", key:"exponent", high:14, low:10},
  {name:"Fraction", label:"Fraction", key:"fraction", high:9, low:0},
];
const presets = new Map([
  [0x3C00,"1"],[0x6400,"1024"],[0x0000,"positive zero"],
  [0x0001,"the smallest positive subnormal"],[0x0400,"the smallest positive normal"],
  [0x4000,"2"],[0x8000,"negative zero"],[0x7BFF,"the largest finite value"],
  [0x7C00,"positive infinity"],[0x7E00,"a NaN encoding"],
]);
const buttons = [];
let bits = 0x3C00;
let view = viewport(decode(bits).ticks, COMPARE_SPAN);

function element(tag, cls, text) {
  const x = document.createElement(tag);
  if (cls) x.className = cls;
  if (text !== undefined) x.textContent = text;
  return x;
}

function createFields() {
  for (const field of fields) {
    const fieldset = element("fieldset", "field " + field.key);
    fieldset.append(element("legend", "", field.name + " · " + (field.high - field.low + 1) +
      (field.high === field.low ? " bit" : " bits")));
    const row = element("div", "bit-row");
    for (let index = field.high; index >= field.low; index--) {
      const cell = element("div", "bit-cell");
      const position = element("p", "bit-index", String(index));
      position.setAttribute("aria-hidden", "true");
      const button = element("button", "bit-toggle");
      button.type = "button";
      button.setAttribute("aria-label", field.label + " bit " + index);
      button.addEventListener("click", () => {
        bits = toggle(bits, index);
        render(field.label + " bit " + index + " is now " + ((bits >> index) & 1) + ".");
      });
      cell.append(position, button);
      row.append(cell);
      buttons.push({index, button});
    }
    const reading = element("p", "field-reading");
    reading.id = field.key + "-reading";
    fieldset.append(row, reading);
    el("bits").append(fieldset);
  }
}

function meaning(d) {
  switch (d.kind) {
    case "Normal":
      return "The stored exponent is " + d.exponent + ", so the scale is 2 to the power " + d.power +
        ". The significand is 1 + " + d.fraction + "/1024. Away from the subnormal range, increasing the effective exponent by one doubles the spacing.";
    case "Subnormal":
      return "A zero exponent field omits the leading 1 here. The fraction counts steps of 2⁻²⁴ from zero. The last subnormal and the first normal are still one step apart.";
    case "Zero":
      return "Two bit patterns encode zero. They occupy the same position on this number line, so stepping skips the duplicate and reaches a signed subnormal.";
    case "Infinity":
      return "All exponent bits are 1 and the fraction is zero. Infinity has no finite distance to its finite neighbor. Only the inward step is available.";
    case "NaN":
      return "All exponent bits are 1 and the fraction is not zero. NaN does not stand for a real number, so it has no previous or next value.";
  }
}

function drawLine(d) {
  const points = visibleValues(view);
  const x = t => 1000 * coordinate(t, view);
  const [left,right] = bounds(view);
  const current = d.ticks !== null && d.ticks >= left && d.ticks <= right;
  const dense = points.length > 1000;
  const occupied = new Set();
  const marks = {normal: [], subnormal: []};
  for (const point of points) {
    const pos = x(point.ticks);
    const band = point.kind === "Normal" ? "normal" : "subnormal";
    // Very wide views can have many marks per screen column. Keep the first
    // actual coordinate in each 1/1000-width bin; never replace it with a grid point.
    const key = band + Math.floor(pos);
    if (dense && occupied.has(key)) continue;
    if (dense) occupied.add(key);
    marks[band].push("M" + pos + " 40v" + (point.kind === "Zero" ? 13 : 10));
  }
  el("normal-values").setAttribute("d",marks.normal.join(""));
  el("subnormal-values").setAttribute("d",marks.subnormal.join(""));
  el("selection-mark").setAttribute("d",current ? "M" + x(d.ticks) + " 23v32" : "");
  const brackets = [];
  for (const dir of [-1,1]) {
    const b = adjacent(bits,dir);
    if (b === null || !current) continue;
    const n = decode(b).ticks;
    if (n === null || n < left || n > right || Math.abs(x(n) - x(d.ticks)) < 18) continue;
    const l = Math.min(x(n),x(d.ticks)), r = Math.max(x(n),x(d.ticks));
    brackets.push("M" + l + " 64v5H" + r + "v-5");
  }
  el("neighbor-gaps").setAttribute("d",brackets.join(""));
  const ruler = axisTicks(view);
  const labels = el("viewport-ticks");
  labels.replaceChildren();
  for (const t of ruler.ticks) {
    const label = element("span","",t.label);
    label.title = t.exact;
    labels.append(label);
  }
  el("ruler-grid").setAttribute("d",ruler.ticks.map(t=>"M"+x(t.ticks)+" 17v59").join(""));
  el("ruler").dataset.left = left;
  el("ruler").dataset.right = right;
  el("ruler").dataset.count = points.length;
  el("view-scale").textContent = "Window width: " + exactDecimal(view.span) +
    (ruler.origin === null ? " number units." : " number units. Tick labels are offsets from " + exactDecimal(ruler.origin) + ".");
  const status = current ? "Selected " + display(d) + " (oxide line)." : d.ticks !== null
    ? "Selected " + display(d) + " is " + (d.ticks < left ? "left of" : "right of") + " the window."
    : d.kind === "NaN" ? "NaN is unordered." : "Infinity has no finite position.";
  el("ruler-caption").textContent = points.length.toLocaleString("en") + (points.length === 1 ? " finite position in view. " : " finite positions in view. ") + status +
    (dense ? " Crowded marks overlap or share columns." : "");
  const crossing = [-1024,1024].some(t=>left < t && t <= right) && points.some(v=>v.kind==="Subnormal");
  el("boundary-note").textContent = crossing ? "Darker ticks are normal; olive ticks include subnormals and zero. Spacing is unchanged at the seam."
    : "Each mark lies at its true numeric position. Stepping moves the selection, not the window.";
  el("zoom-in").setAttribute("aria-disabled",String(view.span === MIN_SPAN));
  el("zoom-out").setAttribute("aria-disabled",String(view.span === MAX_SPAN));
  el("locate").setAttribute("aria-disabled",String(d.ticks === null));
}

const superscript = n => String(n).replace(/[0-9-]/g, ch => "⁰¹²³⁴⁵⁶⁷⁸⁹"[Number(ch)] ?? "⁻");
function drawGapAxis(leftGap, rightGap) {
  const root = el("gap-axis");
  root.replaceChildren();
  const scale = element("div", "gap-scale");
  scale.setAttribute("aria-hidden", "true");
  const tickRail = element("div", "gap-track gap-ticks");
  for (const power of GAP_EXPONENTS) {
    const tick = element("span", "gap-axis-tick", power === 0 ? "1" : "2" + superscript(power));
    tick.style.left = 100 * gapPosition(2 ** (power + 24)) + "%";
    tickRail.append(tick);
  }
  scale.append(tickRail);
  root.append(scale);
  const rows = [["After 1",gap(0x3c00,0x3c01)],["After 1024",gap(0x6400,0x6401)],
    ["Left gap",leftGap],["Right gap",rightGap]];
  for (const [index, [name, g]] of rows.entries()) {
    const row = element("div", "gap-scale" + (index >= 2 ? " gap-active" : ""));
    const rail = element("div", "gap-track");
    const exponent = g === null ? null : Math.log2(g) - 24;
    row.append(element("span", "gap-name", name + " · " + (g === null ? "n/a" : exponent === 0 ? "1" : "2" + superscript(exponent))));
    rail.setAttribute("aria-hidden", "true");
    if (g !== null) {
      const mark = element("span", "gap-dot");
      mark.style.left = 100 * gapPosition(g) + "%";
      mark.dataset.gap = g;
      mark.title = exactDecimal(g);
      rail.append(mark);
    }
    row.append(rail);
    root.append(row);
  }
}

function showLine(d, prev, next) {
  const left = prev === null ? null : decode(prev);
  const right = next === null ? null : decode(next);
  el("prev-value").textContent = left ? display(left) : "None";
  el("line-value").textContent = display(d);
  el("next-value").textContent = right ? display(right) : "None";
  const leftGap = left ? gap(prev, bits) : null;
  const rightGap = right ? gap(bits, next) : null;
  el("gap-prev").textContent = leftGap !== null ? exactDecimal(leftGap) : left ? "Not finite" : "Unavailable";
  el("gap-next").textContent = rightGap !== null ? exactDecimal(rightGap) : right ? "Not finite" : "Unavailable";
  drawLine(d);
  drawGapAxis(leftGap, rightGap);
  const midpoint = right ? midpointDecimal(bits, next) : null;
  el("midpoint").textContent = midpoint === null ? "" : "Midpoint to the next value: " + midpoint +
    ". Round-to-nearest picks the closer endpoint. At an exact tie, ties-to-even selects the endpoint with a zero low bit.";
  el("midpoint").hidden = midpoint === null;
}

function render(change = "") {
  const d = decode(bits);
  const prev = adjacent(bits, -1);
  const next = adjacent(bits, 1);
  el("current-value").textContent = display(d);
  el("kind").textContent = d.kind;
  el("hexadecimal").textContent = hex(bits);
  for (const {index, button} of buttons) {
    const one = (bits >> index) & 1;
    button.textContent = String(one);
    button.setAttribute("aria-pressed", String(Boolean(one)));
  }
  el("sign-reading").textContent = "Stored sign: " + d.sign + (d.kind === "NaN" ? " (raw bit)" : d.sign ? " (negative)" : " (positive)");
  el("exponent-reading").textContent = d.exponent === 31 ? "Stored 31 · special encoding"
    : d.exponent === 0 ? "Stored 0 · effective power −14" : "Stored " + d.exponent + " · effective power " + d.power;
  el("fraction-reading").textContent = "Stored " + d.fraction +
    (d.kind === "Normal" ? " · significand = 1 + " + d.fraction + "/1024"
      : d.kind === "Subnormal" ? " · significand = " + d.fraction + "/1024"
        : d.kind === "NaN" ? " · nonzero payload" : " · all fraction bits are zero");
  el("previous").setAttribute("aria-disabled", String(prev === null));
  el("next").setAttribute("aria-disabled", String(next === null));
  showLine(d, prev, next);
  el("transition").textContent = change;
  el("transition").hidden = !change;
  el("explanation").textContent = "Current: " + display(d) + " · " + d.kind + ". " + meaning(d);
}

for (const [id, direction] of [["previous", -1], ["next", 1]]) {
  el(id).addEventListener("click", () => {
    const next = adjacent(bits, direction);
    if (next === null) return;
    const old = bits;
    const before = decode(old);
    const after = decode(next);
    bits = next;
    const crossed = before.kind !== after.kind;
    const bin = before.kind === "Normal" && after.kind === "Normal" && before.exponent !== after.exponent;
    render(display(before) + " → " + display(after) + " (" + hex(old) + " → " + hex(next) + ")." +
      (crossed ? " Class: " + before.kind + " → " + after.kind + "." : bin ? " Crossed an exponent boundary." : ""));
  });
}
for (const button of document.querySelectorAll("[data-pattern]")) {
  button.addEventListener("click", () => {
    bits = Number.parseInt(button.dataset.pattern, 16);
    const d = decode(bits);
    if (d.ticks !== null) {
      const seam = d.kind === "Zero" || d.kind === "Subnormal" || bits === 0x0400;
      view = viewport(d.ticks, seam ? 16 : bits === 0x7bff ? 2 ** 32 : COMPARE_SPAN);
    }
    render("Loaded " + presets.get(bits) + ".");
  });
}
for (const [id, move] of [
  ["zoom-in", () => resize(view,-1)], ["zoom-out", () => resize(view,1)],
  ["pan-left", () => pan(view,-1)], ["pan-right", () => pan(view,1)],
  ["locate", () => viewport(decode(bits).ticks,view.span)],
]) {
  el(id).addEventListener("click", () => {
    if (el(id).getAttribute("aria-disabled") === "true") return;
    view = move();
    drawLine(decode(bits));
  });
}
el("ruler").addEventListener("click", event => {
  const rect = el("ruler").getBoundingClientRect();
  const chosen = nearestVisible(view, (event.clientX - rect.left) / rect.width);
  if (!chosen) return;
  if (chosen.ticks === 0 && decode(bits).kind === "Zero") return;
  bits = chosen.bits;
  render("Selected " + display(chosen) + " from the viewport.");
});
createFields();
render();
el("explorer").hidden = false;
el("fallback").hidden = true;
