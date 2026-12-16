import {T} from "../../i18n.js";
import {examples, layout} from "./model.js";

const el = id => document.getElementById(id);
const node = (tag, css, content) => {
  const x = document.createElement(tag);
  if (css) x.className = css;
  if (content !== undefined) x.textContent = content;
  return x;
};
let example = examples[0];
let order = [...example.fields];

function drawArray(model) {
  const array = el("byte-maps");
  array.replaceChildren();
  const letters = new Map(example.fields.map(field => [field.name, field.name[0].toUpperCase()]));
  for (let number = 0; number < 2; number++) {
    const start = number * model.stride;
    const panel = node("section", "array-item");
    panel.append(node("h3", "", "items[" + number + "]"),
      node("p", "item-interval", T("Array offsets " + start + "–" + (start + model.size - 1), `配列内のオフセット ${start}–${start + model.size - 1}`)));
    const bytes = node("ol", "byte-grid");
    for (const [i, byte] of model.bytes.entries()) {
      const cell = node("li", "byte-cell byte-" + byte.kind);
      const desc = byte.kind === "field" ? T(byte.name + ", byte " + (byte.index + 1), `${byte.name} の ${byte.index + 1} バイト目`)
        : byte.kind === "tail" ? T("Tail padding", "末尾パディング") : T("Internal padding before " + byte.before, `${byte.before} の前の内部パディング`);
      const token = byte.kind === "field" ? letters.get(byte.name) : byte.kind === "tail" ? "▧" : "·";
      cell.title = T("Offset " + (start + i) + ": " + desc, `オフセット ${start + i}：${desc}`);
      if (byte.kind === "field") cell.dataset.field = byte.name;
      const offset = node("span", "cell-offset", String(start + i));
      const mark = node("b", "", token);
      offset.setAttribute("aria-hidden", "true");
      mark.setAttribute("aria-hidden", "true");
      cell.append(offset, mark, node("span", "sr-byte", cell.title));
      bytes.append(cell);
    }
    panel.append(bytes);
    array.append(panel);
  }
  const key = el("byte-key");
  key.replaceChildren(...example.fields.map(f => node("li", "", letters.get(f.name) + " · " + f.name)),
    node("li", "", T("· Internal padding", "· 内部パディング")), node("li", "", T("▧ · Tail padding", "▧ · 末尾パディング")));
}

function drawFields(model, focus) {
  const table = el("members");
  table.replaceChildren();
  for (const [i, field] of model.members.entries()) {
    const row = node("tr");
    const name = node("th", "", field.name);
    name.scope = "row";
    name.append(node("small", "", field.type));
    row.append(name, ...[field.offset,field.size,field.alignment].map(n => node("td", "num", String(n))));
    const controls = node("td", "move");
    for (const [direction, word, icon] of [[-1,"earlier","↑"],[1,"later","↓"]]) {
      const button = node("button", "", icon);
      button.type = "button";
      button.dataset.move = direction;
      button.dataset.field = field.name;
      button.setAttribute("aria-label", T("Move " + field.name + " " + word, `${field.name} を${word === "earlier" ? "前" : "後ろ"}へ移動`));
      button.setAttribute("aria-disabled", String(!order[i + direction]));
      button.addEventListener("click", () => {
        if (!order[i + direction]) return;
        const before = model.size;
        [order[i], order[i + direction]] = [order[i + direction], order[i]];
        render(T("Moved " + field.name + " " + word + ".", `${field.name} を${word === "earlier" ? "前" : "後ろ"}へ移動しました。`), before, {name:field.name,direction});
      });
      controls.append(button);
    }
    row.append(controls);
    table.append(row);
  }
  if (focus) {
    table.querySelector('button[data-field="' + focus.name + '"][data-move="' + focus.direction + '"]').focus({preventScroll:true});
  }
}

function render(action = "", before = null, focus = null) {
  const model = layout(order);
  for (const [id, value] of [["size",model.size],["alignment",model.alignment],["stride",model.stride],
      ["payload",model.payload],["padding",model.internalPadding + model.tailPadding]]) {
    el(id).textContent = value + " B";
  }
  el("source").textContent = "struct " + example.title + " {\n" + order.map(f => "    " + f.type + " " + f.name + ";").join("\n") + "\n};";
  for (const b of document.querySelectorAll("[data-example]")) b.setAttribute("aria-pressed", String(b.dataset.example === example.id));
  drawArray(model);
  drawFields(model,focus);
  el("result").textContent = [action, before === null ? "" :
    before === model.size ? T("Size unchanged.", "サイズは変わりません。") : T("Size changed from " + before + " to " + model.size + " bytes.", `サイズが ${before} バイトから ${model.size} バイトに変わりました。`),
    T("Field data stays at " + model.payload + " bytes. This order needs " + model.internalPadding +
      " bytes of internal padding and " + model.tailPadding + " bytes of tail padding.", `メンバのデータは ${model.payload} バイトのままです。この順序では内部パディングが ${model.internalPadding} バイト、末尾パディングが ${model.tailPadding} バイトです。`)].filter(Boolean).join(" ");
  el("array-note").textContent = model.tailPadding
    ? T("Without the " + model.tailPadding + " trailing padding bytes, the next element would begin at +" +
        (model.stride - model.tailPadding) + " instead of +" + model.stride +
        ". That offset is not a multiple of " + model.alignment + ", the struct alignment.", `末尾の ${model.tailPadding} バイトがなければ、次の要素は +${model.stride} ではなく +${model.stride - model.tailPadding} から始まります。これは構造体のアラインメント ${model.alignment} の倍数ではありません。`)
    : T("The last field already ends on a multiple of the " + model.alignment +
        "-byte struct alignment. The next element starts immediately at +" + model.stride + ".", `最後のメンバの直後が、構造体の ${model.alignment} バイト境界にそろっています。次の要素はすぐ +${model.stride} から始まります。`);
}
for (const b of document.querySelectorAll("[data-example]")) b.addEventListener("click", () => {
  example = examples.find(x => x.id === b.dataset.example);
  order = [...example.fields];
  render(T("Loaded " + example.title + ".", `例「${example.title}」を読み込みました。`));
});
el("tighten").addEventListener("click", () => {
  const before = layout(order).size;
  const byType = new Map(layout(order).members.map(f => [f.type,f.alignment]));
  order.sort((a,b) => byType.get(b.type) - byType.get(a.type));
  render(T("Ordered by decreasing alignment.", "アラインメントの大きい順に並べ替えました。"), before);
});
el("reset").addEventListener("click", () => {
  order = [...example.fields];
  render(T("Restored declaration order.", "元の宣言順に戻しました。"));
});
render();
el("fallback").hidden = true;
el("explorer").hidden = false;
