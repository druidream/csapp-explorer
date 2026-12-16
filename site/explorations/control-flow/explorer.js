import {T} from "../../i18n.js";
import { programs, viewStep } from "./programs.js";

const $ = id => document.getElementById(id);
const make = (tag, value = "") => {
  const item = document.createElement(tag);
  item.textContent = value;
  return item;
};
const svgNS = "http://www.w3.org/2000/svg";
function svg(tag, attributes, text = "") {
  const element = document.createElementNS(svgNS,tag);
  for (const [key,value] of Object.entries(attributes)) element.setAttribute(key,value);
  element.textContent = text;
  return element;
}
// Presentation text for the shared instruction fixture. Code and mnemonics are not translated.
const ja = {
  "Compare": "比較",
  "Return 1": "1 を返す",
  "Return 0": "0 を返す",
  "Caller": "呼び出し元",
  "taken": "分岐",
  "fall through": "直進",
  "back edge": "ループバック",
  "ret": "ret",
  "Unsigned comparison": "符号なしの比較",
  "Signed comparison": "符号付きの比較",
  "Set flags from a − b without storing the subtraction.": "a − b の結果に応じてフラグを設定します。減算結果自体は保存しません。",
  "Below is unsigned: jump if CF = 1 (a borrow).": "符号なしの「未満」です。CF = 1（借りあり）なら分岐します。",
  "Less is signed: jump if SF ≠ OF (sign corrected for overflow).": "符号付きの「未満」です。オーバーフローを考慮し、SF ≠ OF なら分岐します。",
  "Write the false result. MOV leaves condition flags unchanged.": "偽を表す値を書き込みます。MOV は条件フラグを変更しません。",
  "Return to the caller with 0 in %eax.": "%eax に 0 を入れた状態で呼び出し元に戻ります。",
  "Write the true result. MOV leaves condition flags unchanged.": "真を表す値を書き込みます。MOV は条件フラグを変更しません。",
  "Return to the caller with 1 in %eax.": "%eax に 1 を入れた状態で呼び出し元に戻ります。",
  "2 vs 5": "2 と 5",
  "2 vs 2": "2 と 2",
  "−1 vs 1 (bit pattern)": "−1 と 1 のビット表現",
  "INT_MIN vs 1 (bit pattern)": "INT_MIN と 1 のビット表現",
  "0 vs −1 (bit pattern)": "0 と −1 のビット表現",
  "Counted loop": "カウントループ",
  "Set i = 0": "i = 0 に設定",
  "Test bound": "上限を比較",
  "Increment": "1 を加える",
  "Return i": "i を返す",
  "Initialize i to 0 in %eax. XOR sets ZF and clears CF and OF.": "%eax に置いた i を 0 に初期化します。XOR は ZF を立て、CF と OF をクリアします。",
  "Compare i with limit via i − limit. The subtraction is not stored.": "i − limit で i と limit を比較します。減算結果は保存しません。",
  "Jump to the exit if i ≥ limit (unsigned CF = 0). Otherwise fall through to the loop body.": "i ≥ limit（符号なしで CF = 0）なら終了処理へ分岐し、そうでなければ直後のループ本体に進みます。",
  "Increment i; ADD also updates the condition flags.": "i を 1 増やします。ADD は条件フラグも更新します。",
  "Unconditionally return to the test, which will replace the condition flags.": "無条件で比較へ戻ります。条件フラグは次の比較で上書きされます。",
  "Return the final count to the caller in %eax.": "最終的なカウントを %eax に入れ、呼び出し元に戻ります。",
  "Returned to caller": "呼び出し元へ復帰",
  "The function is complete. Read its result in %eax.": "関数の処理が終わりました。結果は %eax にあります。"
};
const C = text => T(text, ja[text] ?? text);
const END = ["cf_finished","done","Returned to caller","The function is complete. Read its result in %eax."];
const flagBits = [["ZF",0x40,T("Zero", "ゼロ")],["SF",0x80,T("Sign", "符号")],["CF",1,T("Carry / borrow", "桁上がり／借り")],["OF",0x800,T("Overflow", "オーバーフロー")]];
const hex = n => "0x" + n.toString(16).toUpperCase().padStart(8,"0");
let traces, mode="s", compareMode="s", comparisonCase=2, loopCase=2, index=0, selectCase=2;

async function initialize() {
  try {
    const response = await fetch(new URL("trace.json", import.meta.url));
    if (!response.ok) throw new Error("Missing trace");
    traces = await response.json();
    rebuild();
    $("fallback").hidden = true;
    $("explorer").hidden = false;
  } catch {
    $("fallback").textContent = T("The instruction trace is unavailable. Reload the page to try again.", "命令トレースを読み込めませんでした。ページを再読み込みしてください。");
  }
}

function operation(program, pc) {
  const op = pc === END[0] ? END : program.operations.find(o=>o[0]===pc);
  if (!op) throw new Error("Unknown trace position.");
  return op;
}

function diagram(program, trace, state, active) {
  const visited = new Set();
  let last = null;
  for (let i=1; i<=state.index; i++) {
    const before = operation(program, trace[i-1][0])[1];
    const after = operation(program, trace[i][0])[1];
    if (before !== after) {
      last = before+":"+after;
      visited.add(last);
    }
  }
  const figure = $("flow-contents");
  figure.replaceChildren();
  for (const [from,to,d,label,x,y] of program.edges) {
    const key = from+":"+to;
    figure.append(svg("path",{d,"data-edge":key,class:"edge "+(last===key?"recent":visited.has(key)?"visited":"pending"),
      "marker-end":"url(#arrow)"}));
    if (label) figure.append(svg("text",{x,y,class:"edge-label"},C(label)));
  }
  for (const [id,[x,y,label]] of Object.entries(program.blocks)) {
    const group = svg("g",{"data-block":id,class:id===active?"flow-active":""});
    group.append(svg("rect",{x:x-67,y:y-21,width:134,height:42,rx:2}));
    group.append(svg("text",{x,y:y+6},C(label)));
    figure.append(group);
  }
  const current = C(program.blocks[active][2]);
  const edge = last ? last.split(":").map(k=>C(program.blocks[k][2])) : null;
  $("diagram-title").textContent = T("Current block: "+current+(edge
    ? ". Most recent edge: "+edge.join(" to ")+"."
    : ". No block transition yet."),
    `現在のブロック：${current}。${edge ? "直前の遷移：" + edge.join(" → ") + "。" : "ブロック間の遷移はまだありません。"}`);
}

function registerRow(label, value, changed, meaningful = true) {
  const div = make("div");
  if (changed) div.className="state-changed";
  const dd = make("dd", meaningful ? value : "—");
  if (changed) {
    const mark = make("span"," •");
    mark.className="change-mark";
    mark.setAttribute("aria-label",T("changed", "変化あり"));
    dd.append(mark);
  }
  div.append(make("dt",label),dd);
  return div;
}

function render() {
  const program = programs[mode];
  const trace = traces[mode][selectCase];
  const state = viewStep(trace,index);
  index=state.index;
  const [pc,eax,edi,esi,flags]=state.current;
  const [_,block,instruction,hint]=operation(program,pc);
  diagram(program,trace,state,block);
  $("current-block").textContent=C(program.blocks[block][2])+ " · " + (pc===END[0] ? T("complete", "完了") : T("next instruction", "次の命令"));
  const cLine = mode !== "l" ? "return a < b;" : {
    init:"uint32_t i = 0;", test:"while (i < limit)", body:"++i;", exit:"return i;"
  }[block] ?? T("returned", "復帰済み");
  $("c-condition").replaceChildren(document.createTextNode("C: "), make("code",cLine));
  $("instruction").replaceChildren(document.createTextNode("x86-64: "), make("code",C(instruction)), document.createTextNode(" · "+C(hint)));
  const previous = state.prior ? operation(program,state.prior[0]) : null;
  let action = T("Entry snapshot. The sample has not set flags yet.", "関数の入口です。この実例ではまだフラグを設定していません。");
  if (previous) {
    const [mnemonic, target]=previous[2].split(" ");
    const lastBranch = ["jl","jb","jae"].includes(mnemonic);
    const dest = C(program.blocks[block][2]);
    action = lastBranch ? T(mnemonic + (pc===target ? " taken → " : " not taken → ") + dest + ".", `${mnemonic}：${pc===target ? "分岐" : "分岐せず直進"} → ${dest}。`)
      : mnemonic==="jmp"||mnemonic==="ret" ? T(mnemonic+" → "+dest+".", `${mnemonic} → ${dest}。`) : T("Just executed "+previous[2]+".", `実行直後：${previous[2]}。`);
  }
  $("last-action").textContent=action;
  $("progress").textContent=T("Step "+index+" / "+(trace.length-1), `ステップ ${index} / ${trace.length-1}`);
  $("back").setAttribute("aria-disabled",String(!state.prior));
  $("forward").setAttribute("aria-disabled",String(!state.next));
  for (const item of $("listing").children) {
    if (item.dataset.pc===pc) item.setAttribute("aria-current","step");
    else item.removeAttribute("aria-current");
  }
  const meaning = mode==="l" ? ["i","limit",null] : [T("result", "結果"),"a","b"];
  const nonEntry=Boolean(state.prior);
  $("registers").replaceChildren(...[eax,edi,esi].map((v,i)=>meaning[i]===null ? null :
    registerRow(["%eax","%edi","%esi"][i]+" · "+meaning[i],hex(v),nonEntry && v!==state.prior[i+1],
      i!==0 || mode==="l" && nonEntry || mode!=="l" && (pc===END[0]||pc.endsWith("_ret_f")||pc.endsWith("_ret_t")))).filter(Boolean));
  $("flags").replaceChildren(...flagBits.map(([f,mask,name])=>
    registerRow(f+" · "+name,flags & mask ? "1" : "0",index>1 && Boolean((flags^state.prior[4]) & mask),nonEntry)));
}

function rebuild() {
  const program=programs[mode];
  $("case-title").textContent=C(program.title);
  $("source").textContent=program.source;
  $("inputs").replaceChildren(...program.cases.map((label,i)=>{
    const e=make("option",C(label)); e.value=i; return e;
  }));
  $("inputs").value=selectCase;
  const [_pc,_eax,a,b]=traces[mode][selectCase][0];
  const decimal = n=>String(program.signed ? n|0 : n).replace("-","−");
  $("input-reading").textContent=mode==="l" ? "limit = "+a+" ("+hex(a)+")" :
    "a = "+decimal(a)+" ("+hex(a)+") · b = "+decimal(b)+" ("+hex(b)+")";
  $("compare").setAttribute("aria-pressed",String(mode!=="l"));
  $("loop").setAttribute("aria-pressed",String(mode==="l"));
  $("signedness").hidden=mode==="l";
  $("signed").setAttribute("aria-pressed",String(mode==="s"));
  $("unsigned").setAttribute("aria-pressed",String(mode==="u"));
  $("listing").replaceChildren(...program.operations.map(([id,,text])=>{
    const li=make("li"); li.dataset.pc=id;
    li.append(make("span",id+":"),make("code",text));
    return li;
  }));
  render();
}

for (const [id, choose] of [["compare",()=>compareMode],["signed",()=>"s"],["unsigned",()=>"u"],["loop",()=>"l"]]){
  $(id).addEventListener("click",()=>{
    mode=choose();
    if(mode!=="l") compareMode=mode;
    index=0;
    selectCase=mode==="l"?loopCase:comparisonCase;
    rebuild();
  });
}
$("inputs").addEventListener("change",()=>{
  selectCase=Number($("inputs").value);
  if(mode==="l") loopCase=selectCase; else comparisonCase=selectCase;
  index=0;
  rebuild();
  $("inputs").focus();
});
for (const [id,move] of [["forward",()=>index+1],["back",()=>index-1],["reset",()=>0]]) {
  $(id).addEventListener("click",()=>{
    if ($(id).getAttribute("aria-disabled")==="true") return;
    index=move();
    render();
  });
}
initialize();
