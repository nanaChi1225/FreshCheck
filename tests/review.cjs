// Exercise the generated sheet using a minimal DOM without research images.
const assert = require('node:assert/strict');
const fs = require('node:fs');
class Element {
  children = []; dataset = {}; naturalWidth = 1;
  append(...nodes){this.children.push(...nodes)}
  add(option){this.append(option)}
}
global.Option = global.Image = Element;
global.location={pathname:"/review.html"};
global.alert = ()=>{};
const nodes = {};
global.document = {getElementById:id=>nodes[id]??=new Element(),createElement:()=>new Element()};
const script = fs.readFileSync('review.html','utf8').split('<script>')[1].split('</script>')[0];
eval(script + `
const fixture={suggested_label:'fresh_apple'};
items.push(fixture);show(fixture);
const parts=el('grid').children.at(-1).children;
const select=parts[4], check=parts[6].children[0], accept=parts[8];
assert.equal(fixture.label,'');
accept.onclick();assert.equal(fixture.status,'pending');
el('approve').onclick();assert.equal(fixture.label,'');check.checked=true;el('approve').onclick();assert.equal(fixture.label,'fresh_apple');
select.value='spoiled_apple';select.onchange();assert.equal(fixture.label,'');
accept.onclick();assert.equal(fixture.label,'spoiled_apple');
parts[9].onclick();assert.equal(fixture.label,'');assert.equal(fixture.status,'ambiguous');
parts[10].onclick();assert.equal(fixture.status,'excluded');
console.log('Review transitions passed');
`);
for(const id of Object.keys(nodes))delete nodes[id];
eval(script + `
(async()=>{
 assert.equal(el('links').children.length,6);
 const a=el('links').children[3].children[0];
 a.onclick();
 assert.equal(el('batch').value,'spoiled_banana');
 assert.equal(new URL(a.href).searchParams.get('q'),el('query').value);
 assert.equal(original('https://www.kaggle.com/test'),false);
 el('result').value='https://www.google.com/imgres?imgurl=https%3A%2F%2Fexample.org%2Fa.jpg&imgrefurl=https%3A%2F%2Fexample.org%2Fpage';
 el('result').oninput();
 assert.equal(el('page').value,'https://example.org/page');
 assert.equal(el('url').value,'https://example.org/a.jpg');
 el('result').value='https://www.google.com/imgres?imgurl=bad';
 el('result').oninput();
 assert.equal(el('url').value,'');
 const file=new Blob(['test fixture']);
 el('page').value='https://example.org/page';
 el('url').value='https://example.org/a.jpg';
 await el('files').onchange({target:{files:[file]}});
 const r=items.at(-1);
 assert.equal(r.status,'pending');
 assert.equal(r.source_type,'web');
 assert.equal(r.label,'');
 assert.equal(r.source_page_url,'https://example.org/page');
 assert.equal(el('page').value,'');
 let download;
 Element.prototype.click=function(){download=this.href};
 el('reviewer').value='tester';
 el('save').onclick();
 const content=await (await fetch(download)).text();
 assert.ok(content.includes('google_images')&&content.includes('https://example.org/a.jpg'));
 console.log('Google import and CSV passed')
})()
`);
