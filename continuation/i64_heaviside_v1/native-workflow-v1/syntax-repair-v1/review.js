async function reviewSyntaxRepair(IO,H,pin){
 const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
 const enc=x=>JSON.stringify(canon(x),null,2)+"\n",same=(a,b)=>enc(a)===enc(b),checks=[],files=new Map();
 const need=(name,ok)=>{if(!ok)throw Error(name);checks.push(name);};
 async function read(p){if(files.has(p.blob_sha))return files.get(p.blob_sha).raw;const raw=await IO.read(p);need("identity:"+p.path,same(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}));files.set(p.blob_sha,{pin:p,raw});return raw;}
 const D=JSON.parse(await read(pin)),R=JSON.parse(await read(D.original_READY));
 for(const r of [...D.program_routes,D.workflow_route]){
  const old=await read(r.before),now=await read(r.after);let v=old;
  for(const e of r.edits){need("forward count",v.split(e.before).length-1===e.count);v=v.split(e.before).join(e.after);}
  need("complete forward:"+r.after.path,v===now);
  for(const e of r.edits.slice().reverse()){need("inverse count",v.split(e.after).length-1===e.count);v=v.split(e.after).join(e.before);}
  need("complete inverse:"+r.before.path,v===old);
 }
 const F=D.complete_function,support=D.program_routes.find(r=>r.role==="support");
 need("one closing parenthesis",support.after.bytes===support.before.bytes+1&&support.edits.length===1);
 for(const side of ["before","after"]){const raw=await read(support[side]);need("whole native_admission "+side,raw.indexOf(F[side].body)===F.offset&&same(H.identity(F[side].body),F[side].identity));}
 const oldRaw=await read(D.workflow_input.before),newRaw=await read(D.workflow_input.after),old=JSON.parse(oldRaw),now=JSON.parse(newRaw);
 function replace(x,inverse){if(Array.isArray(x))return x.map(v=>replace(v,inverse));if(x&&typeof x==="object"){for(const r of D.program_routes)if(same(x,r[inverse?"after":"before"]))return r[inverse?"before":"after"];return Object.fromEntries(Object.entries(x).map(([k,v])=>[k,replace(v,inverse)]));}return x;}
 const forward=replace(old,false);forward.full_file_bytes=forward.files.reduce((n,p)=>n+p.bytes,0);
 const inverse=replace(now,true);inverse.full_file_bytes=inverse.files.reduce((n,p)=>n+p.bytes,0);
 need("entire JSON forward",enc(forward)===newRaw);need("entire JSON inverse",enc(inverse)===oldRaw);
 need("175 and94 unchanged",now.file_count===175&&now.files.length===175&&now.python_count===94&&now.files.filter(p=>p.path.endsWith(".py")).length===94);
 need("ordered paths",same(now.files.map(p=>p.path),old.files.map(p=>p.path)));
 need("172 whole descriptors unchanged",now.files.filter((p,i)=>same(p,old.files[i])).length===172);
 for(const k of Object.keys(old).filter(k=>!["files","programs","full_file_bytes"].includes(k)))need("unchanged field:"+k,same(now[k],old[k]));
 need("source population",same(D.preserved.source_population,R.source_population));need("native population",same(D.preserved.native_population,R.required_native_population));
 const pf=await read(D.preflight.program),wf=await read(D.workflow_route.after),owf=await read(D.workflow_route.before);
 need("two complete preflights",wf.split(pf.trimEnd().split("\n").map(s=>"          "+s).join("\n")).length-1===2);
 need("exact input in preflight",same(JSON.parse(pf.split("\n")[0].slice("EXPECTED_INPUT = ".length)),D.workflow_input.after));
 need("compile only before entry",pf.includes('compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)')&&!/\bexec\s*\(/.test(pf));
 const lists=x=>[...x.matchAll(/          sparse-checkout: \|\n((?:            [^\n]*\n)+)/g)].map(m=>m[1]);
 need("four checkout lists unchanged",lists(wf).length===4&&same(lists(wf),lists(owf)));
 need("emitter success-gated",wf.split("&& steps.compile.outcome == 'success'").length-1===2);
 for(const mode of ["source","native"]){const part=wf.slice(wf.indexOf("  heaviside-"+mode+":"));need("before "+mode,part.indexOf("id: compile")<part.indexOf("id: execution"));}
 return {schema:"heptatorch.i64-heaviside.syntax-repair.review.v1",status:"PASS_MINIMAL_REPAIR_SOURCE_REVIEW_ONLY",input:pin,checks,check_count:checks.length,whole_files:[...files.values()].map(x=>x.pin),whole_file_count:files.size,whole_bytes:[...files.values()].reduce((n,x)=>n+x.pin.bytes,0),actual_CPython_compile:false,actual_HIA:false,actual_Torch:false};
}
