import {T} from "../../i18n.js";
import { address, byPC, changedState, listing, movedTraceIndex, offsets, word } from "./model.js";

const el = id => document.getElementById(id);
function node(tag, className, text) {
  const e = document.createElement(tag);
  if (className) e.className = className;
  if (text !== undefined) e.textContent = text;
  return e;
}
function marker() {
  return node("span", "changed-marker", T("Changed", "変化あり"));
}

const initialMessage = T("The runner has entered caller. Its return address is already at the top of the stack. Step forward to follow the call to add_one.", "runner から caller に入りました。戻りアドレスはすでにスタックの先頭にあります。進んで add_one の呼び出しを追ってみましょう。");
const errorMessage = T("The recorded trace could not be loaded. The explanation below is still available; reload to try the interactive plate again.", "記録したトレースを読み込めませんでした。下の解説は読めます。図版を操作するにはページを再読み込みしてください。");
const notesJa = {
  caller_push:"呼び出し側が元のフレームポインタを保存します。スタックはアドレスの小さい方向に伸び、%rsp は 8 減ります。",
  caller_frame:"呼び出し側は、現在のスタックポインタをフレームポインタとして使います。スタック自体は動きません。",
  caller_arg:"最初の整数引数を 41 にします。%edi への書き込みで、%rdi の上位 32 ビットもゼロになります。",
  caller_call:"call は直後の popq のアドレス caller_resume をプッシュし、%rsp を 8 減らして add_one へ制御を移します。",
  caller_resume:"呼び出し側に戻りました。pop は元のフレームポインタを復元し、%rsp を 8 増やします。",
  caller_ret:"呼び出し側が runner に戻ります。%rax には 42 が残り、戻りアドレスは有効なスタックの範囲外になります。",
  callee_push:"呼び出された関数は、%rbp を変更する前に呼び出し側のフレームポインタをスタックへ保存します。",
  callee_frame:"呼び出された関数は、保存した %rbp の位置をフレームポインタに設定します。この命令ではプッシュしません。",
  callee_add:"%eax に 41 + 1 を計算します。この lea は算術演算を行い、メモリを読みません。%rax にはゼロ拡張した結果の 42 が入ります。",
  callee_pop:"呼び出し側のフレームポインタを復元します。%rsp は call がプッシュした戻りアドレスを指します。",
  callee_ret:"ret はスタックの先頭から caller_resume を読み、%rsp を 8 増やして呼び出し側の次の命令へ戻ります。元のバイト列は %rsp より下に残っています。",
  runner_return:"呼び出し側が復帰し、記録が終了しました。",
};
const wordsJa = {
  "Unwritten in the sample":"実例では未書き込み",
  "Return address into the runner":"runner への戻りアドレス",
  "Return address into caller":"caller への戻りアドレス",
  "Caller’s saved incoming %rbp":"caller の入口で保存された %rbp",
  "Callee’s saved copy of caller’s %rbp":"呼び出された関数が保存した caller の %rbp",
};
const noteAt = pc => T(byPC.get(pc).note,notesJa[pc]);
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
      const code = node("code", "", instruction.pc === "runner_return" ? T(instruction.line,"runner で実行再開") : instruction.line);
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
      row.next.textContent = index === trace.length - 1 ? T("End", "終了") : T("Next", "次");
    } else {
      row.li.removeAttribute("aria-current");
      row.next.textContent = pc === lastRan ? T("Ran", "実行済み") : "";
    }
  }
  el("step-count").textContent = T("Step " + index + " of " + (trace.length - 1), `ステップ ${index} / ${trace.length - 1}`);
  el("step-note").textContent = direction < 0
    ? T("Rewound to before " + nextInstruction.line + ". ", `${nextInstruction.line} の実行直前に戻りました。`) +
      (index ? T("The preceding step: " + noteAt(trace[index - 1].pc), `直前のステップ：${noteAt(trace[index - 1].pc)}`) : initialMessage)
    : index ? noteAt(trace[index - 1].pc) : initialMessage;
  el("pc-now").textContent = index === trace.length - 1
    ? T("End of trace · control has returned to the runner.", "トレース終了 · 制御は runner に戻りました。")
    : T("Next instruction: " + nextInstruction.line + " in " + nextInstruction.fn + ".", `次の命令：${nextInstruction.fn} の ${nextInstruction.line}。`);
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
    const position = offset === now.rsp ? "%rsp" : offset < now.rsp ? T("Inactive", "範囲外") : T("Active", "範囲内");
    const row = node("tr", [changed?"changed":"", offset < now.rsp?"inactive":"", offset===now.rsp?"pointer":""].filter(Boolean).join(" "));
    const addr = node("th", "", address(offset)); addr.scope = "row";
    const [shown,meaning] = word(now.slots[i]);
    const contents = node("td","");
    contents.append(node("code","",shown), node("span","word-note",T(meaning,wordsJa[meaning])));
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
