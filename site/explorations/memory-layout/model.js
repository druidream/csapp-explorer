// Natural alignment of these fixed-width integer types on System V AMD64.
const types = Object.freeze({uint8_t: 1, uint16_t: 2, uint32_t: 4, uint64_t: 8});
export const examples = [
  {id:"record", title:"Record", fields:[
    {name:"tag", type:"uint8_t"}, {name:"value", type:"uint64_t"},
    {name:"flags", type:"uint8_t"}, {name:"count", type:"uint32_t"},
  ]},
  {id:"sample", title:"Sample", fields:[
    {name:"status", type:"uint8_t"}, {name:"total", type:"uint32_t"},
    {name:"rate", type:"uint16_t"},
  ]},
];
const alignUp = (n, alignment) => Math.ceil(n / alignment) * alignment;

export function layout(fields) {
  if (!Array.isArray(fields) || !fields.length) throw new RangeError("Choose at least one field.");
  const names = new Set();
  const bytes = [];
  let alignment = 1;
  const members = fields.map(({name, type}) => {
    if (typeof name !== "string" || !/^[a-z][a-z0-9_]*$/.test(name) || names.has(name) ||
        !Object.hasOwn(types, type)) throw new RangeError("Expected unique named, supported scalar fields.");
    names.add(name);
    const size = types[type];
    alignment = Math.max(alignment, size);
    const offset = alignUp(bytes.length, size);
    const paddingBefore = offset - bytes.length;
    while (bytes.length < offset) bytes.push({kind:"internal", before:name});
    for (let j = 0; j < size; j++) bytes.push({kind:"field", name, index:j});
    return {name, type, size, alignment:size, offset, paddingBefore};
  });
  const internalPadding = members.reduce((n, field) => n + field.paddingBefore, 0);
  const size = alignUp(bytes.length, alignment);
  const tailPadding = size - bytes.length;
  while (bytes.length < size) bytes.push({kind:"tail"});
  return {size, alignment, stride:size, internalPadding, tailPadding,
    payload:size - internalPadding - tailPadding, members, bytes};
}
