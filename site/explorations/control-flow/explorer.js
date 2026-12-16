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
const END = ["cf_finished","done","Returned to caller","The function is complete. Read its result in %eax."];
const flagBits = [["ZF",0x40,"Zero"],["SF",0x80,"Sign"],["CF",1,"Carry / borrow"],["OF",0x800,"Overflow"]];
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
    $("fallback").textContent = "The instruction trace is unavailable. Reload the page to try again.";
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
    if (label) figure.append(svg("text",{x,y,class:"edge-label"},label));
  }
  for (const [id,[x,y,label]] of Object.entries(program.blocks)) {
    const group = svg("g",{"data-block":id,class:id===active?"flow-active":""});
    group.append(svg("rect",{x:x-67,y:y-21,width:134,height:42,rx:2}));
    group.append(svg("text",{x,y:y+6},label));
    figure.append(group);
  }
  $("diagram-title").textContent = "Current block: "+program.blocks[active][2]+
    (last ? ". Most recent edge: "+last.split(":").map(k=>program.blocks[k][2]).join(" to ")+"."
      : ". No block transition yet.");
}

function registerRow(label, value, changed, meaningful = true) {
  const div = make("div");
  if (changed) div.className="state-changed";
  const dd = make("dd", meaningful ? value : "—");
  if (changed) {
    const mark = make("span"," •");
    mark.className="change-mark";
    mark.setAttribute("aria-label","changed");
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
  $("current-block").textContent=program.blocks[block][2]+ " · " + (pc===END[0] ? "complete" : "next instruction");
  const cLine = mode !== "l" ? "return a < b;" : {
    init:"uint32_t i = 0;", test:"while (i < limit)", body:"++i;", exit:"return i;"
  }[block] ?? "returned";
  $("c-condition").replaceChildren(document.createTextNode("C: "), make("code",cLine));
  $("instruction").replaceChildren(document.createTextNode("x86-64: "), make("code",instruction), document.createTextNode(" · "+hint));
  const previous = state.prior ? operation(program,state.prior[0]) : null;
  let action = "Entry snapshot. The sample has not set flags yet.";
  if (previous) {
    const [mnemonic, target]=previous[2].split(" ");
    const lastBranch = ["jl","jb","jae"].includes(mnemonic);
    const dest = program.blocks[block][2];
    action = lastBranch ? mnemonic + (pc===target ? " taken → " : " not taken → ") + dest + "."
      : mnemonic==="jmp"||mnemonic==="ret" ? mnemonic+" → "+dest+"." : "Just executed "+previous[2]+".";
  }
  $("last-action").textContent=action;
  $("progress").textContent="Step "+index+" / "+(trace.length-1);
  $("back").setAttribute("aria-disabled",String(!state.prior));
  $("forward").setAttribute("aria-disabled",String(!state.next));
  for (const item of $("listing").children) {
    if (item.dataset.pc===pc) item.setAttribute("aria-current","step");
    else item.removeAttribute("aria-current");
  }
  const meaning = mode==="l" ? ["i","limit",null] : ["result","a","b"];
  const nonEntry=Boolean(state.prior);
  $("registers").replaceChildren(...[eax,edi,esi].map((v,i)=>meaning[i]===null ? null :
    registerRow(["%eax","%edi","%esi"][i]+" · "+meaning[i],hex(v),nonEntry && v!==state.prior[i+1],
      i!==0 || mode==="l" && nonEntry || mode!=="l" && (pc===END[0]||pc.endsWith("_ret_f")||pc.endsWith("_ret_t")))).filter(Boolean));
  $("flags").replaceChildren(...flagBits.map(([f,mask,name])=>
    registerRow(f+" · "+name,flags & mask ? "1" : "0",index>1 && Boolean((flags^state.prior[4]) & mask),nonEntry)));
}

function rebuild() {
  const program=programs[mode];
  $("case-title").textContent=program.title;
  $("source").textContent=program.source;
  $("inputs").replaceChildren(...program.cases.map((label,i)=>{
    const e=make("option",label); e.value=i; return e;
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
