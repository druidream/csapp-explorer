import { address, byPC, changedState, listing, movedTraceIndex, offsets, word } from "./model.js";

const el = id => document.getElementById(id);
function node(tag, className, text) {
  const e = document.createElement(tag);
  if (className) e.className = className;
  if (text !== undefined) e.textContent = text;
  return e;
}
function marker() {
  return node("span", "changed-marker", "Changed");
}

const initialMessage = "The runner has entered caller. Its return address is already at the top of the stack. Step forward to follow the call to add_one.";
const errorMessage = "The recorded trace could not be loaded. The explanation below is still available; reload to try the interactive plate again.";
const regLabels = {pc:"%rip", rsp:"%rsp", rbp:"%rbp", rdi:"%rdi", rax:"%rax"};
let trace, index = 0;
const entries = new Map();

function renderListing() {
  for (const fn of ["caller","add_one","runner"]) {
    const section = node("section", "asm-function");
    section.append(node("h4", "", fn));
    const ol = node("ol", "asm-lines");
    for (const instruction of listing.filter(x => x.fn === fn)) {
      const li = node("li", "asm-line");
      const next = node("span", "asm-next");
      next.setAttribute("aria-hidden", "true");
      const code = node("code", "", instruction.line);
      li.append(next, code);
      ol.append(li);
      entries.set(instruction.pc, {li,next});
    }
    section.append(ol);
    el("listing").append(section);
  }
}

function registerValue(key, frame) {
  if (key === "pc") return frame.pc;
  if (key === "rsp") return address(frame.rsp);
  if (key === "rbp") return frame.rbp === null ? "0x0" : address(frame.rbp);
  return String(frame[key]);
}

function render(previous, direction) {
  const now = trace[index];
  const nextInstruction = byPC.get(now.pc);
  const change = changedState(previous, now);
  const lastRan = index ? trace[index - 1].pc : null;
  for (const [pc, row] of entries) {
    row.li.classList.toggle("just-ran", pc === lastRan);
    if (pc === now.pc) {
      row.li.setAttribute("aria-current","step");
      row.next.textContent = index === trace.length - 1 ? "End" : "Next";
    } else {
      row.li.removeAttribute("aria-current");
      row.next.textContent = pc === lastRan ? "Ran" : "";
    }
  }
  el("step-count").textContent = "Step " + index + " of " + (trace.length - 1);
  el("step-note").textContent = direction < 0
    ? "Rewound to before " + nextInstruction.line + ". " +
      (index ? "The preceding step: " + byPC.get(trace[index - 1].pc).note : initialMessage)
    : index ? byPC.get(trace[index - 1].pc).note : initialMessage;
  el("pc-now").textContent = index === trace.length - 1
    ? "End of trace · control has returned to the runner."
    : "Next instruction: " + nextInstruction.line + " in " + nextInstruction.fn + ".";
  el("back").setAttribute("aria-disabled", String(index === 0));
  el("forward").setAttribute("aria-disabled", String(index === trace.length - 1));
  el("reset").setAttribute("aria-disabled", String(index === 0));

  const registers = el("registers");
  registers.replaceChildren();
  for (const [key,label] of Object.entries(regLabels)) {
    const changed = change.registers.has(key);
    const row = node("div", changed ? "register changed" : "register");
    const value = node("dd", "", registerValue(key,now));
    if (changed) value.append(marker());
    row.append(node("dt","",label), value);
    registers.append(row);
  }

  const body = el("stack-slots");
  body.replaceChildren();
  for (const [i,offset] of offsets.entries()) {
    const diff = change.slots[i];
    const changed = diff.wordChanged || diff.activityChanged || diff.pointerChanged;
    const position = offset === now.rsp ? "%rsp" : offset < now.rsp ? "Inactive" : "Active";
    const row = node("tr", [changed?"changed":"", offset < now.rsp?"inactive":"", offset===now.rsp?"pointer":""].filter(Boolean).join(" "));
    const addr = node("th", "", address(offset)); addr.scope = "row";
    const [shown,meaning] = word(now.slots[i]);
    const contents = node("td","");
    contents.append(node("code","",shown), node("span","word-note",meaning));
    const status = node("td","",position);
    if (changed) status.append(marker());
    row.append(addr,contents,status);body.append(row);
  }
}

function walk(delta) {
  const target = movedTraceIndex(index, delta, trace.length);
  if (target === index) return;
  const previous = trace[index];
  index = target;
  render(previous, delta);
}

async function start() {
  const response = await fetch(new URL("./trace.json", import.meta.url));
  if (!response.ok) throw new Error("Trace request failed");
  trace = await response.json();
  if (!Array.isArray(trace) || trace.length !== listing.length || trace.some(x => !byPC.has(x.pc))) throw new Error("Invalid trace");
  renderListing();
  el("forward").addEventListener("click", () => walk(1));
  el("back").addEventListener("click", () => walk(-1));
  el("reset").addEventListener("click", () => {
    if (!index) return;
    const previous = trace[index];
    index = 0;
    render(previous, 0);
  });
  render(trace[0], 0);
  el("explorer").hidden = false;
  el("fallback").hidden = true;
}

start().catch(() => { el("fallback").textContent = errorMessage; });
