import { interpret, limits, preset, resize, step, toggle, weights } from "./model.js";

const el = id => document.getElementById(id);
const ui = el("explorer");
const group = el("bits");
const widthInputs = Array.from(ui.querySelectorAll('input[name="width"]'));
const boundaryNames = {
  tmin: "TMin, the minimum two’s-complement value",
  tmax: "TMax, the maximum two’s-complement value",
  umax: "UMax, the maximum unsigned value",
  zero: "Zero",
};
const decimals = new Intl.NumberFormat("en-US");
const format = value => decimals.format(value).replace("-", "−");
let width = 4;
let pattern = 9;
let buttons = [];

function element(tag, name, text) {
  const node = document.createElement(tag);
  if (name) node.className = name;
  if (text !== undefined) node.textContent = text;
  return node;
}

function drawWeights() {
  group.replaceChildren();
  group.dataset.width = String(width);
  buttons = [];
  for (let high = width - 1; high >= 0; high -= 4) {
    const nibble = element("fieldset", "nibble");
    nibble.append(element("legend", "", "Bits " + high + "–" + (high - 3)));
    const grid = element("div", "bit-grid");
    for (let index = high; index > high - 4; index--) {
      const weight = weights(width, index);
      const cell = element("div", weight.isSign ? "bit-cell sign-bit" : "bit-cell");
      const indexText = element("p", "bit-index", weight.isSign ? "MSB " + index : String(index));
      const button = element("button", "bit-button");
      button.type = "button";
      button.setAttribute("aria-label", "Bit " + index + (weight.isSign ? ", most significant" : "") +
        ". Unsigned weight " + weight.unsigned + ". Two’s-complement weight " + weight.signed + ".");
      button.addEventListener("click", () => {
        pattern = toggle(width, pattern, index);
        const nextDigit = interpret(width, pattern).binary[width - 1 - index];
        show("Bit " + index + " is now " + nextDigit + ". Its weight contributes only when the bit is 1.");
      });
      const unsigned = element("p", "bit-weight", "U +" + format(weight.unsigned));
      const signed = element("p", "bit-weight", "T " + (weight.signed < 0 ? "" : "+") + format(weight.signed));
      for (const node of [indexText, unsigned, signed]) node.setAttribute("aria-hidden", "true");
      cell.append(indexText, button, unsigned, signed);
      grid.append(cell);
      buttons.push(button);
    }
    nibble.append(grid);
    group.append(nibble);
  }
}

function show(change = "") {
  const reading = interpret(width, pattern);
  const { modulus, signWeight } = limits(width);
  el("plate-width").textContent = width + "-bit register";
  el("binary").textContent = reading.binary.match(/.{4}/g).join(" ");
  el("hexadecimal").textContent = reading.hexadecimal;
  el("unsigned").textContent = format(reading.unsigned);
  el("signed").textContent = format(reading.signed);
  buttons.forEach((button, position) => {
    const one = reading.binary[position] === "1";
    button.textContent = one ? "1" : "0";
    button.setAttribute("aria-pressed", String(one));
  });
  const transition = el("transition");
  transition.textContent = change;
  transition.hidden = !change;
  el("interpretation").textContent = reading.signSet
    ? "The leftmost bit is 1. It contributes +" + format(signWeight) + " when unsigned and " +
      format(-signWeight) + " in two’s complement. Subtract " + format(modulus) + " from " +
      format(reading.unsigned) + " to get " + format(reading.signed) + "."
    : "The leftmost bit is 0, so its weight does not contribute. Both readings are " +
      format(reading.unsigned) + ". Flip the highlighted bit to compare them.";
}

for (const option of widthInputs) {
  option.addEventListener("change", () => {
    const next = Number(option.value);
    if (!option.checked || next === width) return;
    const old = width;
    pattern = resize(old, next, pattern);
    width = next;
    drawWeights();
    show(next < old
      ? "Switched to " + next + " bits. Only the rightmost " + next + " bits were kept."
      : "Switched to " + next + " bits. The old bits stayed on the right; the new left bits are zeros.");
  });
}

for (const button of ui.querySelectorAll("[data-preset]")) {
  button.addEventListener("click", () => {
    const name = button.dataset.preset;
    pattern = preset(width, name);
    show("Loaded " + boundaryNames[name] + " for " + width + " bits.");
  });
}

for (const button of ui.querySelectorAll("[data-step]")) {
  button.addEventListener("click", () => {
    const delta = Number(button.dataset.step);
    const action = step(width, pattern, delta);
    pattern = action.next;
    const t = action.before.hexadecimal + " " + (delta > 0 ? "+ 1" : "− 1") + " → " + action.after.hexadecimal + ".";
    const u = "Unsigned: " + format(action.before.unsigned) + " → " +
      format(action.after.unsigned) + (action.unsignedWrap ? " (wraparound)." : ".");
    const v = "Two’s complement: " + format(action.before.signed) + " → " +
      format(action.after.signed) + (action.signedBoundary ? " (crossed the signed boundary in the model)." : ".");
    show(t + " " + u + " " + v);
  });
}

drawWeights();
show();
ui.hidden = false;
el("static-example").hidden = true;
