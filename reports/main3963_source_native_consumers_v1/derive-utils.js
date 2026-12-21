function createUnified3963Derivation(U,G) {
 const identity=raw=>({blob_sha:G(raw,U),...U.identity(raw)}),need=(v,l)=>{if(!v)throw Error(l);};
 const clean=p=>Object.fromEntries(["path","blob_sha","bytes","sha256"].filter(k=>p[k]!==undefined).map(k=>[k,p[k]]));
 const simple=p=>({bytes:p.bytes,sha256:p.sha256});
 const check=(raw,p,l)=>{const q=identity(raw);for(const k of ["blob_sha","bytes","sha256"])if(p[k]!==undefined)need(q[k]===p[k],"whole identity "+l+"/"+k);return q;};
 function editor(initial,origin) {
  let raw=initial;const edits=[];
  function at(offset,before,after,label) {
   need(before.length>0&&raw.slice(offset,offset+before.length)===before,"exact literal "+label);
   const previous=raw;raw=raw.slice(0,offset)+after+raw.slice(offset+before.length);
   need(raw.slice(0,offset)+before+raw.slice(offset+after.length)===previous,"complete inverse "+label);
   edits.push({label,offset,before,after,complete_before:identity(previous),complete_after:identity(raw)});return api;
  }
  function once(before,after,label){const p=raw.indexOf(before);need(p>=0&&raw.indexOf(before,p+before.length)<0,"unique literal "+label);return at(p,before,after,label);}
  function many(before,after,label){need(before!==after&&before.length>0,"nonempty changed literal");const positions=[];for(let p=raw.indexOf(before);p>=0;p=raw.indexOf(before,p+before.length))positions.push(p);need(positions.length>0,"literal exists "+label);positions.reverse().forEach((p,i)=>at(p,before,after,label+"/"+i));return api;}
  function population(map){need(Object.keys(map).sort().join(",")===["3960","3988","3971","44405","31812","3989","3972","44413","31819"].sort().join(","),"exact population mapping");const hits=[];for(const m of raw.matchAll(/[A-Za-z_0-9]+/g)){if(/^[a-fA-F0-9]{40,64}$/.test(m[0]))continue;const next=m[0].replace(/3960|3988|3971|44405|31812|3989|3972|44413|31819/g,k=>map[k]);if(next!==m[0])hits.push([m.index,m[0],next]);}for(const p of hits.reverse())at(...p,"own3963 exact population token");return api;}
  function finish(path){let reverse=raw;for(const e of [...edits].reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"reverse offset "+path);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);check(reverse,e.complete_before,"reverse intermediate");}need(reverse===initial,"entire reverse "+path);return{path,origin:clean(origin),before:identity(initial),after:identity(raw),complete_before:initial,complete_after:raw,edits,whole_inverse:true};}
  const api={once,many,at,population,finish,get:()=>raw};return api;
 }
 function python(v){if(v===null)return"None";if(v===true)return"True";if(v===false)return"False";if(typeof v==="number"||typeof v==="string")return JSON.stringify(v);if(Array.isArray(v))return"["+v.map(python).join(",")+"]";return"{"+Object.entries(v).map(([k,x])=>JSON.stringify(k)+":"+python(x)).join(",")+"}";}
 return{identity,need,clean,simple,check,editor,python};
}
