/** A single-level, cold, read-only cache, with true LRU within each set. */
export const ADDRESS_BITS = 8;
export const MATRIX_SIDE = 4;
export const CELL_BYTES = 4;
export const CAPACITIES = Object.freeze([16,32,64]);
export const BLOCKS = Object.freeze([4,8,16]);
export const DEFAULT = Object.freeze({capacity:32,blockSize:16,ways:1});

export function waysFor(capacity,blockSize) {
  if (!CAPACITIES.includes(capacity) || !BLOCKS.includes(blockSize)) {
    throw new RangeError("Unsupported cache capacity or block size.");
  }
  return [1,2,4].filter(ways => ways <= capacity/blockSize);
}

export function geometry({capacity,blockSize,ways}) {
  if (!waysFor(capacity,blockSize).includes(ways)) throw new RangeError("Unsupported associativity.");
  const lineCount=capacity/blockSize, setCount=lineCount/ways;
  const offsetBits=Math.log2(blockSize), indexBits=Math.log2(setCount);
  return {capacity,blockSize,ways,lineCount,setCount,offsetBits,indexBits,tagBits:ADDRESS_BITS-offsetBits-indexBits};
}

export function decodeAddress(g,address) {
  if (!Number.isInteger(address) || address<0 || address>=2**ADDRESS_BITS) {
    throw new RangeError("Address must be an unsigned 8-bit integer.");
  }
  const block=Math.floor(address/g.blockSize);
  return {address,block,set:block%g.setCount,tag:Math.floor(block/g.setCount),
    offset:address%g.blockSize,start:block*g.blockSize,end:(block+1)*g.blockSize-1};
}

export function traceFor(pattern) {
  if (pattern==="conflict") return [0,32,0,32,0,32].map(address=>({address}));
  if (pattern!=="rows" && pattern!=="columns") throw new RangeError("Unknown trace.");
  return Array.from({length:MATRIX_SIDE**2},(_,i)=>{
    const outer=Math.floor(i/MATRIX_SIDE), inner=i%MATRIX_SIDE;
    const [row,col]=pattern==="rows"?[outer,inner]:[inner,outer];
    return {row,col,address:(row*MATRIX_SIDE+col)*CELL_BYTES};
  });
}

export function simulate(config, addresses) {
  const g=geometry(config);
  if (!Array.isArray(addresses)||addresses.length>64) throw new RangeError("Trace is limited to 64 accesses.");
  const sets=Array.from({length:g.setCount},()=>Array(g.ways).fill(null));
  const seen=new Set(), fullyAssociative=new Map();
  const totals={hits:0,misses:0,evictions:0,compulsory:0,capacity:0,conflict:0};
  const snapshot=access=>({sets:sets.map(row=>row.slice()),totals:{...totals},access});
  const frames=[snapshot(null)];
  for (const [i,address] of addresses.entries()) {
    const field=decodeAddress(g,address);
    const row=sets[field.set];
    let way=row.findIndex(line=>line?.tag===field.tag);
    const hit=way!==-1;
    const referenceHit=fullyAssociative.has(field.block);
    let reason=null,evicted=null;
    if (hit) totals.hits++;
    else {
      totals.misses++;
      reason=!seen.has(field.block)?"compulsory":referenceHit?"conflict":"capacity";
      totals[reason]++;
      way=row.indexOf(null);
      if (way===-1) {
        way=row.reduce((least,line,k)=>line.lastUsed<row[least].lastUsed?k:least,0);
        evicted=row[way].block;
        totals.evictions++;
      }
    }
    row[way]=Object.freeze({tag:field.tag,block:field.block,lastUsed:i+1});
    seen.add(field.block);
    fullyAssociative.delete(field.block);
    fullyAssociative.set(field.block,true);
    if (fullyAssociative.size>g.lineCount) fullyAssociative.delete(fullyAssociative.keys().next().value);
    frames.push(snapshot({...field,hit,reason,evicted,way,referenceHit}));
  }
  return {geometry:g,frames};
}

export function stepIndex(frameCount,index,delta) {
  if (!Number.isInteger(frameCount)||frameCount<1||!Number.isInteger(index)||![-1,0,1].includes(delta)) {
    throw new RangeError("Invalid timeline step.");
  }
  return Math.max(0,Math.min(frameCount-1,index+delta));
}
