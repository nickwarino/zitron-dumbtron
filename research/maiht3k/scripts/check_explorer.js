/* Exercise actual offline filtering, pagination and transcript rendering without a browser. */
'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'../line_audit/explorer.html'),'utf8');
const blob=html.match(/<script type="application\/json" id="data">([\s\S]*?)<\/script>/)[1];
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const els=new Map();
function el(id){if(!els.has(id))els.set(id,{value:'',checked:false,children:[],textContent:id==='data'?blob:'',innerHTML:'',events:{},append(n){this.children.push(n)},addEventListener(n,cb){this.events[n]=cb},scrollIntoView(){},showModal(){this.open=true},close(){this.open=false}});return els.get(id)}
const events={};const ctx={location:{hash:''},addEventListener:(name,cb)=>events[name]=cb,document:{getElementById:el,createElement:()=>({})},window:{},console};
vm.createContext(ctx);vm.runInContext(script,ctx);
const t=ctx.window.auditTest,D=t.data;
assert.equal(t.filtered.length,D.claims.length);
assert.equal((el('results').innerHTML.match(/<article /g)||[]).length,Math.min(30,D.claims.length));
el('hosts').checked=true;t.render();
assert(t.filtered.length>0);
assert(t.filtered.every(c=>/^hosts?$/.test(c.speaker_role)&&!/(quot|attribut|report|joke|sarcasm|advertis|fiction|satire)/i.test(c.speech_act)));
el('hosts').checked=false;el('assessment').value='contradicted';t.render();assert(t.filtered.every(c=>c.assessment==='contradicted'));
const candidate=D.claims.find(c=>c.assessment==='contradicted');el('episode').value=candidate.episode_id;t.render();assert(t.filtered.every(c=>c.episode_id===candidate.episode_id));
el('reset').onclick();el('search').value=candidate.id;el('search').events.input();assert.equal(t.filtered.length,1);
el('results').onclick({target:{closest:()=>({dataset:{claim:candidate.id}})}});assert(el('context').open);assert(el('contextBody').innerHTML.includes('transcript-line hit'));assert(el('contextNote').textContent.includes(candidate.id));el('close').onclick();assert(!el('context').open);
el('reset').onclick();if(D.claims.length>30){el('next').onclick();assert.equal(el('page').textContent,`Page 2 of ${Math.ceil(D.claims.length/30)}`);el('prev').onclick();}
el('search').value='__no_such_claim_592844';t.render();assert.equal(t.filtered.length,0);assert(el('results').innerHTML.includes('No claims match'));
for(const e of D.manifest){el('episode').value=e.id;el('browse').onclick();assert.equal((el('contextBody').innerHTML.match(/class="transcript-line /g)||[]).length,D.transcripts[e.id].length);}
assert.equal(Object.values(D.transcripts).reduce((n,ls)=>n+ls.length,0),D.status.total_lines);
el('reset').onclick();ctx.location.hash='#'+candidate.id;events.hashchange();assert.equal(t.filtered.length,1);assert.equal(t.filtered[0].id,candidate.id);
console.log(`PASS: ${D.claims.length} claims, ${D.manifest.length} full transcripts; filters, pagination, deep links, context, empty states. Visual browser inspection not performed.`);
