function reproduce(p,h){
 const need=(ok,m)=>{if(!ok)throw Error(m);},pin=s=>{const b=h.utf8(s);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)}};const typed={...p.typed},reference={...p.reference},transpose={...p.transpose};const edits=[];
 const bodies=s=>Object.fromEntries([...s.matchAll(/^(?:def|class) ([A-Za-z0-9_]+)[(:]/gm)].map((m,i,all)=>[m[1],s.slice(m.index,all[i+1]?.index??s.length)]));
 const replace=(group,name,items,allowed=[])=>{const before=group[name];need(typeof before==="string","source before "+name);let after=before;for(const e of items){need(after.split(e.before).length===2,"unique "+name+" "+e.before);after=after.replace(e.before,e.after);}let inv=after;for(const e of [...items].reverse()){need(inv.split(e.after).length===2,"reverse "+name);inv=inv.replace(e.after,e.before);}need(inv===before,"whole inverse "+name);const old=bodies(before),neu=bodies(after);need(JSON.stringify(Object.keys(old))===JSON.stringify(Object.keys(neu)),"function population "+name);const changed=Object.keys(old).filter(n=>old[n]!==neu[n]);need(JSON.stringify(changed)===JSON.stringify(allowed),"complete bodies "+name+" "+changed);group[name]=after;edits.push({group:group===typed?"typed":group===reference?"reference4":"transpose72",path:name,before:{...pin(before),text:before},after:{...pin(after),text:after},edits:items,changed_function_bodies:changed});};
 const oldSource="c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26",newSource="7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a",oldELF="97fa28c104a41353418fc58435fcba5f630fc156853e0863568caf54889c1349",ELF=p.actual.ELF.sha256,N=p.actual.ELF.bytes;
 need(ELF==="061d6502c891b1baf1e0fb7bbdf71d5bec4b58daf3d2d3bad1db3fc5dc8c9a14"&&N===7864320,"actual ROOT cold identity");
 const e=(before,after)=>({before,after});
 const old4=pin(typed["fixed4/qualify.py"]);
 replace(typed,"fixed4/qualify.py",[e("SOURCE='"+oldSource+"'","SOURCE='"+newSource+"'"),e("ELF='"+oldELF+"'","ELF='"+ELF+"'"),e("ELF_BYTES=7860224","ELF_BYTES="+N)]);
 const new4=pin(typed["fixed4/qualify.py"]),old12=pin(typed["boundary12/qualify.py"]);
 replace(typed,"boundary12/qualify.py",[e("SOURCE='"+oldSource+"'","SOURCE='"+newSource+"'"),e("SOURCE_BYTES=6412437","SOURCE_BYTES=6413558"),e("ELF='"+oldELF+"'","ELF='"+ELF+"'"),e("ELF_BYTES=7860224","ELF_BYTES="+N),e("FIXED4_GATE=("+old4.bytes+",'"+old4.sha256+"')","FIXED4_GATE=("+new4.bytes+",'"+new4.sha256+"')")]);
 const new12=pin(typed["boundary12/qualify.py"]);
 replace(typed,"boundary12/replay.py",[e("'qualify.py':("+old12.bytes+",'"+old12.sha256+"')","'qualify.py':("+new12.bytes+",'"+new12.sha256+"')")]);
 const oldR=pin(reference["native_records.py"]);
 replace(reference,"native_records.py",[e("SOURCE = '"+oldSource+"'","SOURCE = '"+newSource+"'"),e("ELF = '"+oldELF+"'","ELF = '"+ELF+"'"),e("GATE = '"+old4.sha256+"'","GATE = '"+new4.sha256+"'"),e("len(elf) == 7860224","len(elf) == "+N)],["read_all"]);
 const newR=pin(reference["native_records.py"]);
 replace(reference,"compare-reference.py",[e("'native_records.py': ("+oldR.bytes+", '"+oldR.sha256+"')","'native_records.py': ("+newR.bytes+", '"+newR.sha256+"')")]);
 replace(transpose,"qualify.py",[e("BINARY_SHA = None","BINARY_SHA = '"+ELF+"'"),e("BINARY_BYTES = None","BINARY_BYTES = "+N)]);
 replace(transpose,"compare-reference.py",[e("BINARY_SHA = None","BINARY_SHA = '"+ELF+"'")]);
 need(edits.length===7&&edits.reduce((n,r)=>n+r.edits.length,0)===17,"five typed + two transpose files");
 need(Object.keys(typed).length===15&&Object.keys(reference).length===9&&Object.keys(transpose).length===11,"full runtime populations");
 for(const[name,s]of Object.entries(typed))need(!/__debug__(?:and|or)\b/.test(s),"repaired lexical ancestors "+name);
 const files=Object.fromEntries([["typed",typed],["reference4",reference],["transpose72",transpose]].flatMap(([group,rows])=>Object.entries(rows).map(([name,s])=>[group+"/"+name,{...pin(s),text:s}])));
 return{schema:"heptatorch.bool2044.integrated-entry-prediction.v1",status:"PASS_STATIC_FULL_SOURCE_BINDING",actual_cold:p.actual,files,edits,counts:{files:35,changed_files:7,exact_binding_edits:17,unchanged_files:28},Python_AST_executed:false,native_executed:false,Torch_executed:false};
}