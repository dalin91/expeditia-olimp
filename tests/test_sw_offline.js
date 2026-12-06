/* Offline SW unit test. All storage and fetch calls are inert fixtures. */
const assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm");
const handlers={}, entries=new Map([["index.html", {kind:"shell"}],
                                   ["https://fixture.test/fonts/fonts.css",{kind:"css"}]]);
const never=()=>Promise.reject(new Error("offline fixture"));
let cacheWrites=0, response;
vm.runInNewContext(fs.readFileSync("server/static/sw.js","utf8"),{
  self:{addEventListener:(event,handler)=>handlers[event]=handler},
  caches:{open:async()=>({match:async q=>entries.get(q.url||q),put:async()=>{cacheWrites++}})},
  location:{origin:"https://fixture.test"},
  URL, Response, fetch:never
});
const run=(path,mode="cors")=>{
  response=undefined;
  handlers.fetch({request:{url:"https://fixture.test"+path,mode,method:"GET"},
    respondWith:p=>{response=p},waitUntil:()=>{}});
  return response;
};
(async()=>{
  assert.equal(await run("/api/state"),undefined);
  assert.equal((await run("/","navigate")).kind,"shell");
  assert.equal((await run("/fonts/fonts.css")).kind,"css");
  assert.equal((await run("/audio/absent.mp3")).type,"error");
  assert.equal((await run("/placement/","navigate")).type,"error");
  assert.equal(cacheWrites,0);
  console.log("REZULTAT: offline shell only for navigation; missing audio fails clearly; API stays outside cache");
})().catch(err=>{console.error(err);process.exit(1)});
