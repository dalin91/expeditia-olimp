// Verificarea VECHE din telefon (index.html înainte de etapa 2), păstrată doar ca referință pentru tests/test_check_parity.py.
const nums=s=>(String(s).match(/\d+/g)||[]).map(Number);
function check(part,raw){
  if(part.t==='num'){const v=nums(String(raw).replace(/[ .]/g,''));if(v.length!==1)return[false,'Scrie un singur număr.'];return v[0]===part.v?[true]:[false,'Nu încă. Mai verifică o dată calculul.']}
  if(part.t==='str'){const v=String(raw).replace(/\s/g,'');return part.v.includes(v)?[true]:[false,'Nu încă.']}
  if(part.t==='set'){const v=[...new Set(nums(raw))].sort((a,b)=>a-b);if(!v.length)return[false,'Scrie numerele, separate prin virgulă.'];
    const same=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);if(same(v,part.v)||(part.alt&&same(v,part.alt)))return[true];
    const bad=v.filter(x=>!part.v.includes(x)&&!(part.alt||[]).includes(x));if(bad.length)return[false,`${bad.length===1?'Un număr nu verifică':'Câteva numere nu verifică'} condițiile.`];
    return[false,`Ai găsit ${v.length} din ${part.v.length}. Mai sunt — caută toate cazurile.`]}
  if(part.t==='pairs'){const v=nums(raw);if(v.length%2)return[false,'Scrie perechile complet, ex: (2,5)'];const pr=[];for(let i=0;i<v.length;i+=2)pr.push(v[i]+','+v[i+1]);
    const want=part.v.map(x=>x.join(','));const u=[...new Set(pr)];if(u.length===want.length&&u.every(x=>want.includes(x)))return[true];
    return[false,u.some(x=>!want.includes(x))?'O pereche nu verifică.':'Mai sunt perechi.']}
  if(['yn','cmp','mc'].includes(part.t))return raw===part.v?[true]:[false,'Nu e varianta corectă. Gândește-te din nou.'];
  if(part.t==='arr')return checkArr(part,nums(raw));return[false,'']}
function isPerm(a,n){if(a.length!==n)return false;const s=new Set(a);for(let i=1;i<=n;i++)if(!s.has(i))return false;return true}
function checkArr(part,a){const P=part.p||{};
  if(part.k==='sum2sq'){if(a.length!==2)return[false,'Scrie două numere.'];const s=a[0]*a[0]+a[1]*a[1];return s===P.n?[true]:[false,`${a[0]}² + ${a[1]}² = ${s}, nu ${P.n}.`]}
  if(part.k==='circle'){if(!isPerm(a,P.n))return[false,`Folosește fiecare număr de la 1 la ${P.n} exact o dată.`];
    for(let i=0;i<P.n;i++){const t=[a[i],a[(i+1)%P.n],a[(i+2)%P.n]];const s=t[0]+t[1]+t[2];if(s>P.k)return[false,`Vecinii ${t.join(', ')} au suma ${s} > ${P.k}.`]}return[true]}
  if(part.k==='rows3'){if(!isPerm(a,9))return[false,'Folosește numerele 1–9 exact o dată.'];const r=[0,1,2].map(i=>a[3*i]+a[3*i+1]+a[3*i+2]).sort((x,y)=>x-y);
    return r[1]===r[0]+1&&r[2]===r[1]+1?[true]:[false,`Sumele pe linii sunt ${r.join(', ')} — nu sunt consecutive.`]}
  if(part.k==='rowsT'){if(!isPerm(a,9))return[false,'Folosește numerele 1–9 exact o dată.'];const r=[0,1,2].map(i=>a[3*i]+a[3*i+1]+a[3*i+2]).sort((x,y)=>x-y),t=[...P.t].sort((x,y)=>x-y);
    return r.every((x,i)=>x===t[i])?[true]:[false,`Sumele pe linii sunt ${r.join(', ')}.`]}
  if(part.k==='cols'){const R=P.r,Cc=P.c;if(!isPerm(a,R*Cc))return[false,`Folosește numerele 1–${R*Cc} exact o dată.`];
    const cs=Array.from({length:Cc},(_,j)=>{let s=0;for(let i=0;i<R;i++)s+=a[i*Cc+j];return s});const so=[...cs].sort((x,y)=>x-y);
    if(P.mode==='equal')return cs.every(x=>x===cs[0])?[true]:[false,`Sumele pe coloane: ${cs.join(', ')}.`];
    return so.every((x,i)=>i===0||x===so[i-1]+1)?[true]:[false,`Sumele pe coloane: ${cs.join(', ')} — nu sunt consecutive.`]}
  return[false,'']}
