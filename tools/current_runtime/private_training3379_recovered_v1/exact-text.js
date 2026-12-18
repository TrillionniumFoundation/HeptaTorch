function createExactHiaTextTools(identity) {
  "use strict";
  const HEADER="hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n";
  const need=(v,m)=>{if(!v)throw Error(m);};
  const same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
  function functions(raw,header=true){let cursor=header?HEADER.length:0;need(!header||raw.startsWith(HEADER),"whole HIA header");const out={};for(const m of raw.matchAll(/^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n/gm)){need(m.index===cursor&&!Object.hasOwn(out,m[1]),"consecutive unique whole functions");out[m[1]]=m[0];cursor=m.index+m[0].length;}need(cursor===raw.length,"whole HIA EOF");return out;}
  function rename(body,oldName,newName){const old="fn "+oldName+"(",current="fn "+newName+"(";need(body.startsWith(old)&&body.split(old).length===2&&!body.includes(current),"one whole declaration alias");const raw=body.replace(old,current);need(raw.replace(current,old)===body,"whole declaration inverse");return raw;}
  function bodyEdits(original,edits){let out=original;for(const e of edits){need(e.before&&e.after&&e.before!==e.after&&out.split(e.before).length-1===e.count,"complete body edit multiplicity");out=out.split(e.before).join(e.after);}
    let inverse=out;for(const e of [...edits].reverse()){need(inverse.split(e.after).length-1===e.count,"complete body inverse multiplicity");inverse=inverse.split(e.after).join(e.before);}need(inverse===original,"complete body inverse");return out;}
  function transact(original,replacements,added,expected,count,label){
    const before=functions(original),afterNames=Object.keys(added),records=[];let global=original;
    for(const [name,after]of Object.entries(replacements)){const old=before[name];need(old&&after&&old!==after&&global.split(old).length===2,"one original whole body "+name);records.push({operation:"replace",name,original_offset:original.indexOf(old),before:old,after});global=global.replace(old,after);}
    for(const name of afterNames)need(!Object.hasOwn(before,name),"fresh entire added name");
    const suffix=Object.values(added).join("");if(suffix){need(!original.includes(suffix),"fresh entire suffix");records.push({operation:"append",original_offset:original.length,before:"",after:suffix,names:afterNames});global+=suffix;}
    const ordered=[...records].sort((a,b)=>a.original_offset-b.original_offset),parts=[];let cursor=0,shift=0;
    for(const r of ordered){need(r.original_offset>=cursor&&original.slice(r.original_offset,r.original_offset+r.before.length)===r.before,"whole nonoverlapping original position");parts.push(original.slice(cursor,r.original_offset),r.after);r.derived_offset=r.original_offset+shift;cursor=r.original_offset+r.before.length;shift+=r.after.length-r.before.length;}
    const source=parts.join("")+original.slice(cursor);need(source===global,"whole positional and global forwards agree");
    let inverse=source,positional=source;for(const r of [...ordered].reverse()){need(positional.slice(r.derived_offset,r.derived_offset+r.after.length)===r.after,"whole exact derived inverse interval");positional=positional.slice(0,r.derived_offset)+r.before+positional.slice(r.derived_offset+r.after.length);
      if(r.operation==="append"){need(inverse.endsWith(r.after)&&inverse.split(r.after).length===2,"whole unique suffix inverse");inverse=inverse.slice(0,-r.after.length);}else{need(inverse.split(r.after).length===2,"one entire inverse body");inverse=inverse.replace(r.after,r.before);}}
    need(inverse===original&&positional===original,"both complete parent byte inverses");
    const current=functions(source);need(Object.keys(current).length===count,"whole function count");for(const [name,body]of Object.entries(before))need(current[name]===(replacements[name]||body),"every original body accounted for");for(const [name,body]of Object.entries(added))need(current[name]===body,"every added body accounted for");
    const pin=identity(source);if(expected)same(pin,expected,"whole existing child source identity");
    return{source,proof:{label,parent:identity(original),source:pin,functions:count,changed:Object.keys(replacements),added:afterNames,whole_global_forward:true,whole_positional_forward:true,whole_global_inverse:true,whole_positional_inverse:true,complete_edits:ordered,unrelated_whole_bodies_unchanged:true,Python_or_native_executed:false}};
  }
  return{need,same,functions,rename,bodyEdits,transact,HEADER};
}
