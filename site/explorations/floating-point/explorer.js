import {T} from "../../i18n.js";
import { GAP_EXPONENTS, COMPARE_SPAN, MIN_SPAN, MAX_SPAN, axisTicks, bounds, coordinate, gapPosition, nearestVisible, pan, resize, visibleValues, viewport } from "./line.js";
import { adjacent, decode, display, exactDecimal, gap, hex, midpointDecimal, toggle } from "./model.js";

const el = id => document.getElementById(id);
const kind = name => ({Normal:T("Normal","正規化数"),Subnormal:T("Subnormal","非正規化数"),
  Zero:T("Zero","ゼロ"),Infinity:T("Infinity","無限大"),NaN:"NaN"})[name];
const fields = [
  {name:T("Sign", "符号部"), label:T("Sign", "符号部"), key:"sign", high:15, low:15},
  {name:T("Exponent", "指数部"), label:T("Exponent", "指数部"), key:"exponent", high:14, low:10},
  {name:T("Fraction", "仮数部"), label:T("Fraction", "仮数部"), key:"fraction", high:9, low:0},
];
const presets = new Map([
  [0x3C00,"1"],[0x6400,"1024"],[0x0000,T("positive zero", "正のゼロ")],
  [0x0001,T("the smallest positive subnormal", "最小の正の非正規化数")],[0x0400,T("the smallest positive normal", "最小の正の正規化数")],
  [0x4000,"2"],[0x8000,T("negative zero", "負のゼロ")],[0x7BFF,T("the largest finite value", "最大の有限値")],
  [0x7C00,T("positive infinity", "正の無限大")],[0x7E00,T("a NaN encoding", "NaN のビット表現")],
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
      (field.high === field.low ? T(" bit", " ビット") : T(" bits", " ビット"))));
    const row = element("div", "bit-row");
    for (let index = field.high; index >= field.low; index--) {
      const cell = element("div", "bit-cell");
      const position = element("p", "bit-index", String(index));
      position.setAttribute("aria-hidden", "true");
      const button = element("button", "bit-toggle");
      button.type = "button";
      button.setAttribute("aria-label", T(field.label + " bit " + index, `${field.label}のビット ${index}`));
      button.addEventListener("click", () => {
        bits = toggle(bits, index);
        render(T(field.label + " bit " + index + " is now " + ((bits >> index) & 1) + ".",
          `${field.label}のビット ${index} が ${(bits >> index) & 1} になりました。`));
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
      return T("The stored exponent is " + d.exponent + ", so the scale is 2 to the power " + d.power +
        ". The significand is 1 + " + d.fraction + "/1024. Away from the subnormal range, increasing the effective exponent by one doubles the spacing.", `保存された指数部は ${d.exponent} なので、倍率は 2 の ${d.power} 乗です。有効数字は 1 + ${d.fraction}/1024 です。正規化数では実効指数が 1 増えるごとに間隔が 2 倍になります。`);
    case "Subnormal":
      return T("A zero exponent field omits the leading 1 here. The fraction counts steps of 2⁻²⁴ from zero. The last subnormal and the first normal are still one step apart.", "指数部がゼロのため、先頭に暗黙の 1 はありません。仮数部はゼロから 2⁻²⁴ 刻みで何段進むかを示します。最大の正の非正規化数と最小の正の正規化数も 1 段だけ離れています。");
    case "Zero":
      return T("Two bit patterns encode zero. They occupy the same position on this number line, so stepping skips the duplicate and reaches a signed subnormal.", "ゼロには二つのビット表現があります。数直線では同じ位置にあるため、重複したゼロを飛ばして正または負の非正規化数に進みます。");
    case "Infinity":
      return T("All exponent bits are 1 and the fraction is zero. Infinity has no finite distance to its finite neighbor. Only the inward step is available.", "指数部はすべて 1、仮数部はゼロです。無限大と隣の有限値との距離は有限ではありません。有限値に近づく方向にだけ移動できます。");
    case "NaN":
      return T("All exponent bits are 1 and the fraction is not zero. NaN does not stand for a real number, so it has no previous or next value.", "指数部はすべて 1 で、仮数部はゼロではありません。NaN は実数ではないため、前後の値はありません。");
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
  el("view-scale").textContent = T("Window width: " + exactDecimal(view.span) +
    (ruler.origin === null ? " number units." : " number units. Tick labels are offsets from " + exactDecimal(ruler.origin) + "."), `表示範囲の幅：${exactDecimal(view.span)}。${ruler.origin === null ? "" : "目盛りは " + exactDecimal(ruler.origin) + " からの相対値です。"}`);
  const status = current ? T("Selected " + display(d) + " (oxide line).", `選択値：${display(d)}（赤茶色の線）。`) : d.ticks !== null
    ? T("Selected " + display(d) + " is " + (d.ticks < left ? "left of" : "right of") + " the window.", `選択値 ${display(d)} は表示範囲の${d.ticks < left ? "左" : "右"}にあります。`)
    : d.kind === "NaN" ? T("NaN is unordered.", "NaN には大小関係がありません。") : T("Infinity has no finite position.", "無限大に有限の座標はありません。");
  el("ruler-caption").textContent = T(points.length.toLocaleString("en") + (points.length === 1 ? " finite position in view. " : " finite positions in view. "), `範囲内の有限値：${points.length.toLocaleString("ja")} 個。`) + status +
    (dense ? T(" Crowded marks overlap or share columns.", " 密集した目盛りは重なるか、同じ列にまとめて表示されます。") : "");
  const crossing = [-1024,1024].some(t=>left < t && t <= right) && points.some(v=>v.kind==="Subnormal");
  el("boundary-note").textContent = crossing ? T("Darker ticks are normal; olive ticks include subnormals and zero. Spacing is unchanged at the seam.", "濃い目盛りは正規化数、オリーブ色の目盛りは非正規化数とゼロです。境界で間隔は変わりません。")
    : T("Each mark lies at its true numeric position. Stepping moves the selection, not the window.", "目盛りは実際の数値の位置にあります。前後に進む操作では、表示範囲は動かず選択値だけが移動します。");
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
  const rows = [[T("After 1", "1 の直後"),gap(0x3c00,0x3c01)],[T("After 1024", "1024 の直後"),gap(0x6400,0x6401)],
    [T("Left gap", "左側の間隔"),leftGap],[T("Right gap", "右側の間隔"),rightGap]];
  for (const [index, [name, g]] of rows.entries()) {
    const row = element("div", "gap-scale" + (index >= 2 ? " gap-active" : ""));
    const rail = element("div", "gap-track");
    const exponent = g === null ? null : Math.log2(g) - 24;
    row.append(element("span", "gap-name", name + " · " + (g === null ? T("n/a", "なし") : exponent === 0 ? "1" : "2" + superscript(exponent))));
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
  el("prev-value").textContent = left ? display(left) : T("None", "なし");
  el("line-value").textContent = display(d);
  el("next-value").textContent = right ? display(right) : T("None", "なし");
  const leftGap = left ? gap(prev, bits) : null;
  const rightGap = right ? gap(bits, next) : null;
  el("gap-prev").textContent = leftGap !== null ? exactDecimal(leftGap) : left ? T("Not finite", "有限ではない") : T("Unavailable", "定義なし");
  el("gap-next").textContent = rightGap !== null ? exactDecimal(rightGap) : right ? T("Not finite", "有限ではない") : T("Unavailable", "定義なし");
  drawLine(d);
  drawGapAxis(leftGap, rightGap);
  const midpoint = right ? midpointDecimal(bits, next) : null;
  el("midpoint").textContent = midpoint === null ? "" : T("Midpoint to the next value: " + midpoint +
    ". Round-to-nearest picks the closer endpoint. At an exact tie, ties-to-even selects the endpoint with a zero low bit.", `次の値との中点：${midpoint}。最近接丸めでは近い側の値を選びます。ちょうど中点なら、偶数丸めによって最下位ビットが 0 の値を選びます。`);
  el("midpoint").hidden = midpoint === null;
}

function render(change = "") {
  const d = decode(bits);
  const prev = adjacent(bits, -1);
  const next = adjacent(bits, 1);
  el("current-value").textContent = display(d);
  el("kind").textContent = kind(d.kind);
  el("hexadecimal").textContent = hex(bits);
  for (const {index, button} of buttons) {
    const one = (bits >> index) & 1;
    button.textContent = String(one);
    button.setAttribute("aria-pressed", String(Boolean(one)));
  }
  el("sign-reading").textContent = T("Stored sign: ", "保存された符号：") + d.sign + (d.kind === "NaN" ? T(" (raw bit)", "（ビット値）") : d.sign ? T(" (negative)", "（負）") : T(" (positive)", "（正）"));
  el("exponent-reading").textContent = d.exponent === 31 ? T("Stored 31 · special encoding", "保存値 31 · 特殊な表現")
    : d.exponent === 0 ? T("Stored 0 · effective power −14", "保存値 0 · 実効指数 −14") : T("Stored ", "保存値 ") + d.exponent + T(" · effective power ", " · 実効指数 ") + d.power;
  el("fraction-reading").textContent = T("Stored ", "保存値 ") + d.fraction +
    (d.kind === "Normal" ? T(" · significand = 1 + ", " · 有効数字 = 1 + ") + d.fraction + "/1024"
      : d.kind === "Subnormal" ? T(" · significand = ", " · 有効数字 = ") + d.fraction + "/1024"
        : d.kind === "NaN" ? T(" · nonzero payload", " · ゼロでないペイロード") : T(" · all fraction bits are zero", " · 仮数部はすべてゼロ"));
  el("previous").setAttribute("aria-disabled", String(prev === null));
  el("next").setAttribute("aria-disabled", String(next === null));
  showLine(d, prev, next);
  el("transition").textContent = change;
  el("transition").hidden = !change;
  el("explanation").textContent = T("Current: " + display(d) + " · " + d.kind + ". " + meaning(d), `現在値：${display(d)} · ${kind(d.kind)}。${meaning(d)}`);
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
      (crossed ? T(" Class: " + before.kind + " → " + after.kind + ".", " 分類：" + kind(before.kind) + " → " + kind(after.kind) + "。") : bin ? T(" Crossed an exponent boundary.", " 指数の境界を越えました。") : ""));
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
    render(T("Loaded " + presets.get(bits) + ".", `${presets.get(bits)}を読み込みました。`));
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
  render(T("Selected " + display(chosen) + " from the viewport.", `表示範囲から ${display(chosen)} を選択しました。`));
});
createFields();
render();
el("explorer").hidden = false;
el("fallback").hidden = true;
