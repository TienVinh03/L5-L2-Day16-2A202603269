// Exercise the reviewer logic in an isolated DOM stub, without touching user labels.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../review_day16_B.html'),'utf8');
const payload=html.match(/<script id="dataset" type="application\/json">([\s\S]*?)<\/script>/)[1];
const app=html.match(/<script>\s*('use strict';[\s\S]*?)<\/script>/)[1];
const items=JSON.parse(payload);assert.equal(items.length,39);assert.equal(new Set(items.map(x=>x.id)).size,39);
assert.ok(items.every(x=>x.image.startsWith('data:image/jpeg;base64,')));
const elements=new Map();
function element(){return {value:'',textContent:'',style:{},classList:{toggle(){},remove(){}},setAttribute(){},addEventListener(){},replaceChildren(){},append(){},focus(){},click(){},showModal(){},close(){}};}
const document={getElementById(id){if(!elements.has(id))elements.set(id,element());return elements.get(id);},createElement:element};
document.getElementById('dataset').textContent=payload;document.getElementById('filter').value='all';
const store=new Map();
const sandbox={document,localStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)},setTimeout:()=>1,clearTimeout(){},confirm:()=>true,Blob,URL,console};
vm.createContext(sandbox);vm.runInContext(app,sandbox);
const run=s=>vm.runInContext(s,sandbox);
assert.equal(run('DATA.filter(x=>state[x.id].confirmed).length'),0);
assert.equal(run('state[DATA[0].id].reviewer'),'Vũ Tiến Vinh');
assert.equal(run('state[DATA[18].id].reviewer'),'Vũ Tiến Vinh');
assert.equal(run('state[DATA[19].id].reviewer'),'Lê Văn Khởi');
assert.equal(run('state[DATA[38].id].reviewer'),'Lê Văn Khởi');
assert.equal(run('DATA.every(x=>state[x.id].verified===x.ai.verified)'),true);
assert.equal(run('makeCSV().split("\\r\\n").length'),41);
run("change('verified','true');change('reason','Bản nháp');");
assert.equal(run("makeCSV().includes('\"true\"')"),false,'draft must not count as reviewed');
run("change('reviewer','');document.getElementById('confirm').onclick()");
assert.equal(run('state[DATA[0].id].confirmed'),false,'reviewer is required');
run("change('reviewer','QA ONLY');change('reason','Người đứng, có áo \\\"trắng\\\"\\nở bên phải');document.getElementById('confirm').onclick();");
assert.equal(run('state[DATA[0].id].confirmed'),true);
assert.equal(run("makeCSV().includes('\"true\"')"),true);
assert.ok(run("makeCSV().includes('\\\"\\\"trắng\\\"\\\"')"));
assert.equal(run("validBackup({schema:'day16-review-v1',items:state})"),true);
assert.equal(run("validBackup({schema:'day16-review-v1',items:{}})"),false);
run("show(DATA[0].id);change('reason','Sửa nhận xét')");
assert.equal(run('state[DATA[0].id].confirmed'),false,'editing requires reconfirmation');
assert.equal(run("makeCSV().includes('\"true\"')"),false);
// Empty and whitespace-only reasons fall back at explicit confirmation only.
run("show(DATA[1].id);change('reviewer','QA ONLY');change('verified',DATA[1].ai.verified);change('reason','   ');document.getElementById('confirm').onclick();");
assert.equal(run('state[DATA[1].id].confirmed'),true);
assert.equal(run('state[DATA[1].id].reason'),items[1].ai.reason.trim());
// Opposing labels must never inherit a contradictory AI observation.
run("show(DATA[2].id);change('reviewer','QA ONLY');change('verified',DATA[2].ai.verified==='true'?'false':'true');change('reason','');document.getElementById('confirm').onclick();");
assert.equal(run('state[DATA[2].id].confirmed'),true);
assert.notEqual(run('state[DATA[2].id].reason'),items[2].ai.reason);
assert.ok(run("state[DATA[2].id].reason.includes('khác nhãn Codex')"));
// No verdict still cannot be confirmed even when a suggestion is available.
run("show(DATA[3].id);change('reviewer','QA ONLY');change('verified','');document.getElementById('confirm').onclick();");
assert.equal(run('state[DATA[3].id].confirmed'),false);
// With defaults, one explicit click confirms the proposed label and reason.
run("show(DATA[4].id);document.getElementById('confirm').onclick();");
assert.equal(run('state[DATA[4].id].confirmed'),true);
assert.equal(run('state[DATA[4].id].verified'),items[4].ai.verified);
assert.equal(run('state[DATA[4].id].reason'),items[4].ai.reason.trim());
// Migration fills legacy blanks but retains reviewed rows and deliberate edits.
run("var legacy=blank();legacy[DATA[0].id]={verified:'',reason:'',reviewer:'',scene_id:'unknown',confirmed:false};legacy[DATA[19].id]={verified:'true',reason:'Đã kiểm',reviewer:'Người kiểm cũ',scene_id:'unknown',confirmed:true};applyDefaults(legacy);");
assert.equal(run('legacy[DATA[0].id].reviewer'),'Vũ Tiến Vinh');
assert.equal(run('legacy[DATA[0].id].verified'),items[0].ai.verified);
assert.equal(run('legacy[DATA[19].id].reviewer'),'Người kiểm cũ');
run("legacy[DATA[0].id].verified='';applyDefaults(legacy)");
assert.equal(run('legacy[DATA[0].id].verified'),'');
run("document.getElementById('filter').value='vinh'");assert.equal(run('visible().length'),19);
run("document.getElementById('filter').value='khoi'");assert.equal(run('visible().length'),20);
run("document.getElementById('filter').value='hard'");assert.equal(run('visible().length'),7);
console.log('PASS: offline images, draft export, validation, custom reasons, empty-reason fallback, opposite-label consistency, CSV escaping, backups, reconfirmation, filters');
