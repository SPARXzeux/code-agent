import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const html=fs.readFileSync(new URL('../browser/index.html',import.meta.url),'utf8');
const output=process.argv[2];
assert(output, 'Supply destination ZIP path');
class Element {
  constructor(){this.textContent='';this.value='';this.disabled=false;this.children=[];this.classList={toggle(){}};this.files=[];this.scrollHeight=0;this.scrollTop=0;}
  replaceChildren(){this.children=[]}
  append(e){this.children.push(e)}
  click(){return this.onclick?.()}
}
let elements=Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],new Element()]));
elements.project.value='test-project';
const radios=[{value:'demo'},{value:'live'}];
const document={getElementById:id=>elements[id],querySelector:()=>radios[0],querySelectorAll:()=>radios,createElement:()=>new Element()};
let alerts=[],blob;
const context=vm.createContext({document,TextEncoder,Blob,AbortController,Uint8Array,DataView,console,URL:{createObjectURL(x){blob=x;return 'blob:mock'},revokeObjectURL(){}},setTimeout:(fn)=>{return globalThis.setTimeout(fn,1)},alert:x=>alerts.push(x)});
vm.runInContext(html.split('<script>')[1].split('</script>')[0],context);
await elements.run.onclick();
assert.match(alerts.pop(),/Select both/);
console.log('PASS: blocks missing architecture inputs');
elements.sample.onclick();
assert.match(elements.docname.textContent,/example loaded/);
await elements.run.onclick();
assert.equal(elements.statustext.textContent,'Completed');
assert.equal(elements.count.textContent,5);
assert.match(elements.validation.textContent,/passed/);
console.log('PASS: loads sample, generates five files and validates');
elements.files.children.find(x=>x.textContent==='repository.py').click();
assert.match(elements.code.textContent,/class Repository/);
console.log('PASS: source file selection');
elements.download.onclick();
assert(blob instanceof Blob);
fs.writeFileSync(output,Buffer.from(await blob.arrayBuffer()));
console.log('PASS: ZIP export generated');
const promise=elements.run.onclick();elements.cancel.onclick();await promise;
assert.equal(elements.statustext.textContent,'cancelled');
console.log('PASS: cancellation');
