function derivePermuteVersionFunctions(I,B,H){
const checks=[],need=(v,m)=>{checks.push({check:m,passed:!!v});if(!v)throw Error(m);};
function id(raw,p){const a=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(a[k]===p[k],"whole fixed "+p.path+" "+k);return a;}
  function structure(name,body){
    const h=/^fn ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\) -> \([^\n]*\) effects\([^\n]*\) entry\(([^\n]*)\)\n/.exec(body);
    need(h&&h[1]===name&&body.endsWith("\nend\n"),"whole named entry "+name);
    const rows=[...body.matchAll(/^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)$/gm)];
    const blocks=new Map(rows.map(r=>[r[1],r[2]?r[2].split(","):[]]));
    need(blocks.size===rows.length,"unique labels "+name);
    const defs=[...body.matchAll(/^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =/gm)].map(r=>r[1]);
    const params=rows.flatMap(r=>r[2]?r[2].split(",").map(x=>x.split(":")[0]):[]);
    need(new Set(defs.concat(params)).size===defs.length+params.length,"unique SSA "+name);
    need(rows.every(r=>!r[2]||r[2].split(",").length<=16),"max16 args "+name);
    need(rows.filter(r=>r[1]===h[3]).length===1&&blocks.get(h[3]).join(",")===h[2],"exact entry parameters "+name);
    for(const line of body.split("\n")){
      const jump=line.startsWith("  jump "),branch=line.startsWith("  branch ");
      if(!jump&&!branch)continue;
      const t=[...line.matchAll(/([A-Za-z_][A-Za-z0-9_]*)\(([^()]*)\)/g)];
      need(t.length===(jump?1:2),"whole branch syntax "+name);
      for(const q of t)need(blocks.has(q[1])&&blocks.get(q[1]).length===(q[2]?q[2].split(",").length:0),"target arity "+name+" "+q[1]);
    }
    return {blocks:blocks.size,SSA:defs.length+params.length};
  }

const changed=[],added=[];
for(const r of I.replacements){const raw=B[r.unit.blob_sha];id(raw,r.unit);const re=new RegExp("^fn "+r.name+"\\([^\\n]* entry\\([^\\n]+\\)\\n","m"),m=re.exec(raw);need(!!m,"actual fn header "+r.name);const end=raw.indexOf("\nend\n",m.index),before=raw.slice(m.index,end+5);structure(r.name,before);let after=before;for(const e of r.literal_edits){need(after.slice(e.offset,e.offset+e.before.length)===e.before,"exact forward span "+r.name);after=after.slice(0,e.offset)+e.after+after.slice(e.offset+e.before.length);}let inverse=after;for(const e of r.literal_edits.slice().reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse span "+r.name);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}need(inverse===before,"whole immediate function inverse "+r.name);const stats=structure(r.name,after);changed.push({name:r.name,unit:r.unit.name,unit_before:r.unit,offset:m.index,before:{source:before,...H.identity(before)},after:{source:after,...H.identity(after)},complete_inverse:inverse,literal_edits:r.literal_edits,structure:stats});}
for(const a of I.additions){need(!changed.some(r=>r.name===a.name),"new helper distinct");const stats=structure(a.name,a.raw);added.push({...a,...H.identity(a.raw),structure:stats});}
need(changed.length===4&&added.length===5,"exact four replacements and five helpers");
return {schema:"heptatorch.permute.inverse-vjp-version.complete-function-milestone.v1",status:"SOURCE_FUNCTION_MILESTONE_NOT_NATIVE_QUALIFICATION",source:I.base_source,parent_retained_component:I.parent_retained_component,parent_retained_source:I.parent_retained_source,scope:I.scope,changed_functions:changed,added_functions:added,checks,checked:checks.length,full64_constructed:false,actual_CPython:false,actual_compiler:false,actual_native:false};
}
