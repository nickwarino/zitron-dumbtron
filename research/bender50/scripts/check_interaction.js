// Exercise the report's actual inline script without browser or DOM inspection.
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(__dirname+'/../site/emily-bender-50-capability-claims.html','utf8');
const decode=s=>s.replaceAll('&quot;','"').replaceAll('&#x27;',"'").replaceAll('&amp;','&').replaceAll('&lt;','<').replaceAll('&gt;','>');
const claims=[...html.matchAll(/<article class="claim"[^>]+data-topic="([^"]*)" data-search="([^"]*)"/g)].map(m=>({dataset:{topic:decode(m[1]),search:decode(m[2])},hidden:false}));
assert.equal(claims.length,50);
const el={};for(const id of ['search','topic','count','empty','print'])el[id]={value:'',hidden:false,events:{},addEventListener(t,fn){this.events[t]=fn;}};
let printed=false;const nav={addEventListener(t,fn){this.fn=fn;}};
const ctx={document:{getElementById:id=>el[id],querySelectorAll:q=>q==='.claim'?claims:[nav]},window:{print:()=>{printed=true;}}};
vm.createContext(ctx);vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
el.search.value='impossible unmatched token qzx';el.search.events.input();assert(claims.every(c=>c.hidden));assert(!el.empty.hidden);
el.search.value='';el.topic.value=claims[0].dataset.topic;el.topic.events.change();assert(claims.filter(c=>!c.hidden).every(c=>c.dataset.topic===el.topic.value));
nav.fn();assert(claims.every(c=>!c.hidden));assert.equal(el.count.textContent,'50 statements');
el.print.events.click();assert(printed);console.log('PASS:actual embedded search,topic filter,empty state,rank navigation reset,and print handler.');
