const katex=require('katex'),fs=require('fs');
const c=JSON.parse(fs.readFileSync(__dirname+'/content.latex.json','utf8'));
const un=t=>t.replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
const REL=/^(=|<|>|\\Rightarrow(?![a-zA-Z])|\\Leftrightarrow(?![a-zA-Z])|\\le(?![a-zA-Z])|\\ge(?![a-zA-Z])|\\neq(?![a-zA-Z]))/;
const OP=/^(\+|-|\\cdot(?![a-zA-Z])|:)/;
function cut(tex,RE){const out=[];let d=0,start=0;for(let i=0;i<tex.length;i++){const ch=tex[i];
  if(ch==='\\'&&(tex[i+1]==='{'||tex[i+1]==='}')){i++;continue}
  if(ch==='{')d++;else if(ch==='}')d--;else if(d===0&&i>start){const m=tex.slice(i).match(RE);if(m){out.push(tex.slice(start,i));start=i;i+=m[0].length-1}}}
  out.push(tex.slice(start));return out.filter(s=>s.trim())}
function split(tex){if(tex.length<=26)return[tex];let parts=cut(tex,REL);const res=[];
  for(const p of parts){if(p.length<=30){res.push(p);continue}const ops=cut(p,OP);let acc='';
    for(const o of ops){if(acc&&acc.length+o.length>24){res.push(acc);acc=o}else acc+=o}if(acc)res.push(acc)}return res}
const ml=(t,disp)=>katex.renderToString(t,{output:'mathml',displayMode:disp,throwOnError:true}).replace(/<annotation[\s\S]*?<\/annotation>/,'').replace('<semantics>','').replace('</semantics>','');
const re=/<(span|div) class="(m|md)">([\s\S]*?)<\/\1>/g;let n=0,sp=0;
const conv=s=>s.replace(re,(all,tag,cls,tex)=>{n++;tex=un(tex);if(cls==='md')return `<div class="md">${ml(tex,true)}</div>`;
  const segs=[];let k=0;const OV=/\\overline\{([^{}]*)\}/g;let mm;
  while((mm=OV.exec(tex))){segs.push(['t',tex.slice(k,mm.index)]);segs.push(['o',mm[1]]);k=mm.index+mm[0].length}segs.push(['t',tex.slice(k)]);
  return segs.map(([ty,x])=>{if(ty==='o')return '<span class="ovl">'+x.replace(/[a-z]/g,'<i>$&</i>')+'</span>';
    if(!x.trim())return x.length?' ':'';const ch=split(x);if(ch.length>1)sp++;return ch.map(y=>ml(y,false)).join('<wbr>')}).join('')});
const walk=o=>{if(Array.isArray(o))return o.map(walk);if(o&&typeof o==='object'){const r={};for(const k in o)r[k]=walk(o[k]);return r}return typeof o==='string'?conv(o):o};
const out=walk(c);const OUT=__dirname+'/content.full.json';
// apoi split_content.py împarte în conținut public + răspunsuri private
fs.writeFileSync(OUT,JSON.stringify(out));console.log('converted',n,'split',sp,'bytes',fs.statSync(OUT).size);
