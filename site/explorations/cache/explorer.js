import {T} from "../../i18n.js";
import {ADDRESS_BITS, DEFAULT, MATRIX_SIDE, CELL_BYTES, decodeAddress, waysFor, traceFor, simulate, stepIndex} from "./model.js";

const $ = id => document.getElementById(id);
const el = (tag,text) => {
  const node=document.createElement(tag);
  if (text!==undefined) node.textContent=text;
  return node;
};
const hex = n=>"0x"+n.toString(16).toUpperCase().padStart(2,"0");
const geometryType = g => g.ways===1 ? T("Direct mapped", "ダイレクトマップ") : g.setCount===1 ? T("Fully associative", "完全連想") : T(g.ways+"-way set associative", `${g.ways} ウェイ・セットアソシアティブ`);
let config={...DEFAULT}, pattern="rows", completed=0, model, trace;

function updateWays() {
  const choices=waysFor(config.capacity,config.blockSize);
  if (!choices.includes(config.ways)) config.ways=choices.at(-1);
  $("ways").replaceChildren(...choices.map(n=>{
    const option=el("option",T(String(n)+(n===1?" way":" ways"), `${n} ウェイ`));
    option.value=n;
    return option;
  }));
  $("ways").value=config.ways;
}

function build() {
  updateWays();
  trace=traceFor(pattern);
  model=simulate(config,trace.map(it=>it.address));
  completed=0;
  const g=model.geometry;
  $("geometry").textContent=T(geometryType(g)+" · "+g.setCount+(g.setCount===1?" set":" sets")+" × "+g.ways+
    (g.ways===1?" way":" ways")+" × "+g.blockSize+" B.", `${geometryType(g)} · ${g.setCount} セット × ${g.ways} ウェイ × ${g.blockSize} B`);
  for (const b of document.querySelectorAll("button[data-pattern]")) b.setAttribute("aria-pressed",String(pattern===b.dataset.pattern));
  $("matrix-figure").hidden=pattern==="conflict";
  $("conflict-note").hidden=pattern!=="conflict";
  renderComparison();
  render();
}

function dataPair(name,value) {
  const d=el("div");
  d.append(el("dt",name),el("dd",value));
  return d;
}

function renderBits(field, g, access) {
  const bits=$("bits");
  bits.replaceChildren(...field.address.toString(2).padStart(ADDRESS_BITS,"0").split("").map((digit,i)=>{
    const t=el("span",digit);
    t.className=i<g.tagBits?"bit-tag":i<g.tagBits+g.indexBits?"bit-index":"bit-offset";
    return t;
  }));
  $("address-state").textContent=(access?T("· last read ", "· 直前の読み取り "):T("· next read ", "· 次の読み取り "))+hex(field.address);
  $("fields").replaceChildren(dataPair(T("Tag · "+g.tagBits+" bits", `タグ · ${g.tagBits} ビット`),hex(field.tag)),
    dataPair(T("Set index · "+g.indexBits+" bits", `セットインデックス · ${g.indexBits} ビット`),String(field.set)),
    dataPair(T("Block offset · "+g.offsetBits+" bits", `ブロック内オフセット · ${g.offsetBits} ビット`),field.offset+" B"),
    dataPair(T("Aligned block", "ブロックの範囲"),hex(field.start)+"–"+hex(field.end)));
}

function renderCache(g, frame) {
  const hdr=el("tr"), key=el("th",T("Set", "セット"));
  key.scope="col";
  hdr.append(key);
  for(let way=0;way<g.ways;way++){
    const h=el("th",T("Way "+way, `ウェイ ${way}`));
    h.scope="col";
    hdr.append(h);
  }
  $("line-head").replaceChildren(hdr);
  $("line-body").replaceChildren(...frame.sets.map((set,s)=>{
    const row=el("tr"), title=el("th",String(s));
    title.scope="row";
    row.append(title);
    for(const [w,line] of set.entries()){
      const td=el("td"), value=el("span",line?"V=1":"V=0");
      const picked=frame.access?.set===s&&frame.access.way===w;
      value.className="valid";
      td.append(value,el("span",line?T("Tag "+hex(line.tag), `タグ ${hex(line.tag)}`):T("Empty", "空")));
      if(line) td.title=T("Memory starts at "+hex(line.block*g.blockSize)+"; last used at step "+line.lastUsed, `メモリ上の開始アドレス：${hex(line.block*g.blockSize)}。最終参照：ステップ ${line.lastUsed}。`);
      if(picked){
        td.className="line-active";
        const note=el("span",T("Used", "使用"));
        note.className="active-label";
        td.append(note);
      }
      row.append(td);
    }
    return row;
  }));
}

function renderTrace(access) {
  $("trace-strip").replaceChildren(...trace.map(({address},i)=>{
    const item=el("li",hex(address));
    if(i<completed) item.className="trace-done";
    if(i===completed-1){item.classList.add("trace-current");item.setAttribute("aria-current","step");}
    return item;
  }));
  if(pattern==="conflict") return;
  const visited=new Set(trace.slice(0,completed).map(x=>x.address));
  const selected=access?.address ?? trace[0].address;
  const grid=$("matrix");
  const header=el("tr");
  header.append(el("td"));
  for(let k=0;k<MATRIX_SIDE;k++){
    const th=el("th","C"+k);
    th.scope="col";
    header.append(th);
  }
  const head=el("thead");
  head.append(header);
  const body=el("tbody");
  for(let r=0;r<MATRIX_SIDE;r++){
    const row=el("tr"), th=el("th","R"+r);
    th.scope="row";
    row.append(th);
    for(let c=0;c<MATRIX_SIDE;c++){
      const address=(r*MATRIX_SIDE+c)*CELL_BYTES;
      const cell=el("td",hex(address));
      if(visited.has(address)) cell.className="cell-read";
      if(access && address>=access.start && address<=access.end) cell.classList.add("cell-in-block");
      if(address===selected){
        cell.classList.add("cell-current");
        cell.setAttribute("aria-current","true");
      }
      row.append(cell);
    }
    body.append(row);
  }
  grid.replaceChildren(head,body);
  $("matrix-note").textContent=access
    ? T("Outlined cell: the read. Underlined cells are in its memory block.", "枠付きは読み取った要素です。下線付きは同じメモリブロックに入っています。")
    : T("Outlined cell: the first read. No cache lines are valid yet.", "枠付きは最初に読み取る要素です。キャッシュラインはまだすべて無効です。");
}

function renderComparison(){
  const outcomes=["rows","columns"].map((order,i)=>{
    const {frames}=simulate(config,traceFor(order).map(x=>x.address));
    const {hits,misses}=frames.at(-1).totals, n=hits+misses;
    const row=el("div"), label=el("p",T((i?T("Column-major", "列優先"):T("Row-major", "行優先"))+" · "+hits+" / "+n+" hits", `${i?"列優先":"行優先"} · ${hits} / ${n} ヒット`));
    const gauge=el("div"), fill=el("span");
    gauge.className="hit-gauge";gauge.setAttribute("aria-hidden","true");
    fill.style.width=100*hits/n+"%";
    gauge.append(fill);
    row.append(label,gauge);
    return {row,hits};
  });
  $("compare").replaceChildren(...outcomes.map(x=>x.row));
  const [row,column]=outcomes.map(x=>x.hits);
  $("compare-note").textContent=row===column
    ? T("These orders tie in this geometry. Try 32 B capacity and 16 B blocks to expose the difference.", "この構成では、どちらも同じヒット数です。差を見るには容量 32 B、ブロックサイズ 16 B を試してください。")
    : T("A row visits adjacent elements first. A column jumps one row (16 B) between reads.", "行方向では隣の要素を先に読みます。列方向では 1 行分（16 B）ずつ離れた要素を読みます。");
}

function render(){
  const g=model.geometry, frame=model.frames[completed], access=frame.access;
  const addr=access??decodeAddress(g,trace[0].address);
  $("counter").textContent=T("Step "+completed+" / "+trace.length, `ステップ ${completed} / ${trace.length}`);
  $("back").setAttribute("aria-disabled",String(completed===0));
  $("forward").setAttribute("aria-disabled",String(completed===trace.length));
  if(!access){
    $("read-summary").textContent=T("Cold cache", "空のキャッシュ");
    $("read-explanation").textContent=T("Every line is invalid. Step forward to read "+hex(addr.address)+".", `すべてのラインが無効です。1 ステップ進めて ${hex(addr.address)} を読み取ります。`);
  }else{
    const entry=trace[completed-1];
    const origin=T("address "+hex(access.address)+(entry.row===undefined?"":" at A["+entry.row+"]["+entry.col+"]"), `アドレス ${hex(access.address)}${entry.row===undefined ? "" : " · A["+entry.row+"]["+entry.col+"]"}`);
    $("read-summary").textContent=(access.hit?T("Hit", "ヒット"):T(access.reason+" miss", ({compulsory:"初回ミス",capacity:"容量ミス",conflict:"競合ミス"})[access.reason]))+" · "+origin;
    const destination=T("set "+access.set+", way "+access.way, `セット ${access.set} のウェイ ${access.way}`);
    const why={compulsory:T("first visit to this block", "このブロックへの初回アクセス"),capacity:T("the same-size fully associative reference also misses", "同容量の完全連想の参照キャッシュでもミス"),
      conflict:T("the same-size fully associative reference hits", "同容量の完全連想の参照キャッシュではヒット")};
    $("read-explanation").textContent=access.hit?T("The tag matches a valid line in "+destination+".", `${destination}の有効なラインとタグが一致しました。`)
      :T("Load "+hex(access.start)+"–"+hex(access.end)+" into "+destination+" ("+why[access.reason]+"). ", `${hex(access.start)}–${hex(access.end)} を${destination}に読み込みました（${why[access.reason]}）。`)+
       (access.evicted===null?T("An invalid line is available.", "空いている無効なラインを使用します。"):T("Evict the block starting at "+hex(access.evicted*g.blockSize)+".", `${hex(access.evicted*g.blockSize)} から始まるブロックを追い出しました。`));
  }
  renderBits(addr,g,access);renderCache(g,frame);renderTrace(access);
  const counters=[[T("Hits", "ヒット"),"hits"],[T("Misses", "ミス"),"misses"],[T("Evictions", "追い出し"),"evictions"],[T("Compulsory", "初回ミス"),"compulsory"],
    [T("Capacity misses", "容量ミス"),"capacity"],[T("Conflict misses", "競合ミス"),"conflict"]];
  $("counts").replaceChildren(...counters.map(([label,id])=>{
    const cell=dataPair(label,String(frame.totals[id]));
    cell.id="total-"+id;
    return cell;
  }));
}

for(const [id,key] of [["capacity","capacity"],["block-size","blockSize"],["ways","ways"]]){
  $(id).addEventListener("change",()=>{
    config={...config,[key]:Number($(id).value)};
    build();
  });
}
$("back").addEventListener("click",()=>{completed=stepIndex(model.frames.length,completed,-1);render();});
$("forward").addEventListener("click",()=>{completed=stepIndex(model.frames.length,completed,1);render();});
$("reset").addEventListener("click",()=>{completed=0;render();});
for(const b of document.querySelectorAll("button[data-pattern]")) b.addEventListener("click",()=>{pattern=b.dataset.pattern;build();});
build();
$("fallback").hidden=true;
$("explorer").hidden=false;
