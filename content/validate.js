const katex=require('katex'),fs=require('fs');
const c=JSON.parse(fs.readFileSync(__dirname+'/content.latex.json','utf8'));
const re=/<(span|div) class="(m|md)">([\s\S]*?)<\/\1>/g;let n=0,bad=0;
const un=t=>t.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
const walk=o=>{if(typeof o==='string'){let m;while((m=re.exec(o))){n++;try{katex.renderToString(un(m[3]),{throwOnError:true,displayMode:m[2]==='md'})}catch(e){bad++;console.log('BAD',m[3],e.message.slice(0,80))}}}else if(o&&typeof o==='object')Object.values(o).forEach(walk)};
walk(c);console.log('math',n,'bad',bad);
