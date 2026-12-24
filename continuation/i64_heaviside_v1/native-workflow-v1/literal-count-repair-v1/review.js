async function reviewLiteralCountRepair(IO,H,proofPin){
  const seen=new Map(),checks=[];
  const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
  const encode=x=>JSON.stringify(canonical(x),null,2)+"\n";
  const equal=(a,b)=>encode(a)===encode(b);
  const need=(value,label)=>{if(!value)throw Error(label);checks.push(label);};
  async function whole(pin){const raw=await IO.read(pin),id=H.identity(raw);need(id.blob_sha===pin.blob_sha&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole "+pin.path+" "+pin.blob_sha);seen.set(pin.blob_sha,{path:pin.path,...id});return raw;}
  function literals(before,after,edits,label,oldKey="before",newKey="after"){
    let value=before;
    for(let i=0;i<edits.length;i++){const e=edits[i],left=e[oldKey],right=e[newKey];
      need(typeof left==="string"&&typeof right==="string"&&left.length>0&&right.length>0&&left!==right&&typeof e.count==="number"&&Number.isInteger(e.count)&&e.count>0,label+" typed distinct positive "+i);
      need(value.split(left).length-1===e.count,label+" exact forward multiplicity "+i);value=value.split(left).join(right);
    }
    need(value===after,label+" whole forward");
    for(let i=edits.length-1;i>=0;i--){const e=edits[i];need(value.split(e[newKey]).length-1===e.count,label+" exact inverse multiplicity "+i);value=value.split(e[newKey]).join(e[oldKey]);}
    need(value===before,label+" whole inverse");
  }
  function patchJSON(original,ledger,inverse){
    const value=JSON.parse(JSON.stringify(original));
    for(const e of (inverse?ledger.slice().reverse():ledger)){
      let parent=value;for(const k of e.path.slice(0,-1))parent=parent[k];
      const key=e.path[e.path.length-1],before=inverse?e.after:e.before,after=inverse?e.before:e.after;
      need(equal(parent[key],before),"JSON exact prior "+e.path.join(".")+" "+inverse);
      parent[key]=JSON.parse(JSON.stringify(after));
    }return value;
  }
  const D=JSON.parse(await whole(proofPin)),C=JSON.parse(await whole(D.root_core_derivation));
  need(D.schema==="heptatorch.heaviside.declared-literal-count-cascade.v1","fixed cascade schema");
  need(equal(D.program_route.before,C.before)&&equal(D.program_route.after,C.after)&&equal(D.program_route.edits,C.edits),"root complete four literal binding");
  const oldCode=await whole(C.before),newCode=await whole(C.after);literals(oldCode,newCode,C.edits,"controls");
  need(C.edits.length===4,"exactly four helper literals");
  const marker="def replay_literals(",start=oldCode.indexOf(marker),end=oldCode.indexOf("\ndef ",start+marker.length),newStart=newCode.indexOf(marker),newEnd=newCode.indexOf("\ndef ",newStart+marker.length);
  need(start>=0&&end>start&&newStart===start&&newEnd>newStart,"whole helper span");
  need(oldCode.slice(0,start)===newCode.slice(0,newStart)&&oldCode.slice(end)===newCode.slice(newEnd),"all code outside replay_literals unchanged");
  need(newCode.includes('type(edit["count"]) is int and edit["count"] > 0')&&newCode.includes('result.count(left) == edit["count"]')&&newCode.includes('result.count(right) == edit["count"]'),"declared exact integer multiplicities");
  const LD=JSON.parse(await whole(D.models.derivation));
  need(equal(LD.edits.map(e=>e.count),[4,1,1])&&equal(D.models.declared_counts,[4,1,1]),"actual fixed three lazy groups 4 1 1");
  const oldModel=await whole(D.models.before),newModel=await whole(D.models.after);literals(oldModel,newModel,LD.edits,"whole original lazy model","old","new");
  const values={};
  for(const route of D.json_routes){
    const br=await whole(route.before),ar=await whole(route.after),bv=JSON.parse(br),av=JSON.parse(ar);
    need(encode(bv)===br&&encode(av)===ar,route.role+" exact original canonical formatting");
    need(encode(patchJSON(bv,route.ledger,false))===ar,route.role+" complete JSON forward");
    need(encode(patchJSON(av,route.ledger,true))===br,route.role+" complete JSON inverse");
    values[route.role]={before:bv,after:av,route};
  }
  const I=values.source_input.after,K=values.cold_input.after,W=values.workflow_input.after,Wold=values.workflow_input.before;
  need(D.json_routes.length===3,"exactly source cold workflow JSON routes");
  need(I.fixed_dependencies.length===127,"source127 fixed dependencies");
  need(K.file_count===129&&K.files.length===129&&K.python_count===61,"cold129 61");
  need(W.file_count===175&&W.files.length===175&&W.python_count===94,"workflow175 94");
  need(new Set(W.files.map(p=>p.path)).size===175&&W.files.filter(p=>p.path.endsWith(".py")).length===94,"exact unique175 and Python94");
  need(equal(W.files.map(p=>p.path),Wold.files.map(p=>p.path)),"all175 original paths and order unchanged");
  need(W.full_file_bytes===W.files.reduce((n,p)=>n+p.bytes,0)&&K.full_file_bytes===K.files.reduce((n,p)=>n+p.bytes,0),"all byte totals derived from full lists");
  need(W.full_file_bytes-Wold.full_file_bytes===58&&W.full_file_bytes===9571845,"only58 extra runtime input bytes");
  const registry=new Map(W.files.map(p=>[p.path,p]));
  for(const [name,pins]of [["source",I.fixed_dependencies],["cold",K.files]])for(const p of pins)need(equal(registry.get(p.path),p),name+" full fixed descriptor "+p.path);
  need(equal(I.owner147_extension.program,C.after),"source invokes repaired controller");
  need(equal(K.source_input,values.source_input.route.after)&&equal(W.core_input,K.source_input),"cold and workflow bind exact new SOURCE");
  need(equal(W.cold_input,values.cold_input.route.after),"workflow binds exact new cold input");
  const changed=W.files.filter((p,i)=>!equal(p,Wold.files[i]));
  need(equal(changed.map(p=>p.path).sort(),[C.after.path,W.core_input.path,W.cold_input.path].sort()),"only three workflow registry entries change");
  for(const k of ["budgets","deadlines_seconds","phase_order","console","scope","execution","qualification","programs","core_program","execution_input","retained_commit","retained_tree","retained_files"])
    need(equal(W[k],Wold[k]),"complete "+k+" unchanged");
  for(const [name,p]of Object.entries(D.unchanged_runtime_roles)){await whole(p);need(equal(registry.get(p.path),p),"unchanged executable "+name);}
  let preflight,oldPreflight,wf,oldWF;
  for(const route of D.text_routes){const br=await whole(route.before),ar=await whole(route.after);literals(br,ar,route.edits,route.role);if(route.role==="preflight"){preflight=ar;oldPreflight=br;}else if(route.role==="workflow"){wf=ar;oldWF=br;}}
  need(typeof preflight==="string"&&typeof wf==="string","both preflight and workflow present");
  const first=preflight.split("\n")[0];need(first.startsWith("EXPECTED_INPUT = ")&&equal(JSON.parse(first.slice("EXPECTED_INPUT = ".length)),values.workflow_input.route.after),"preflight exact full workflow-input pin");
  need(preflight.slice(first.length)===oldPreflight.slice(oldPreflight.indexOf("\n")),"entire preflight body unchanged");
  const indented=preflight.trimEnd().split("\n").map(l=>"          "+l).join("\n");
  need(wf.split(indented).length-1===2,"both complete inline preflight bodies exact");
  need(wf.split("--input-sha256 "+W.core_input.sha256).length===1,"WF does not bypass top workflow input");
  need(wf.split("--input-sha256 "+values.workflow_input.route.after.sha256).length-1===4,"four complete CLI workflow input bindings");
  const sparse=x=>[...x.matchAll(/sparse-checkout: *\|\n((?:[ \t]+\/[^\n]+\n)+)/g)].map(m=>m[1].split("\n").filter(Boolean).map(l=>l.trim().slice(1)));
  const ss=sparse(wf);need(ss.length===4&&equal(ss,sparse(oldWF)),"four sparse lists byte-equivalent and ordered");
  need(ss[0].length===177&&ss[1].length===68&&ss[2].length===177&&ss[3].length===68,"177 68 current and retained lists unchanged");
  need(equal(ss[0].slice().sort(),W.files.map(p=>p.path).concat([values.workflow_input.route.after.path,D.text_routes.find(r=>r.role==="workflow").after.path]).sort())&&equal(ss[0],ss[2]),"both current sparse exact175 plus input and workflow");
  need(W.budgets.console_bytes===2097152&&D.preserved.console_bytes===2097152,"original2MiB console retained");
  need(D.actual_CPython_of_this_repair===false&&D.actual_HIA===false&&D.actual_Torch===false&&D.native_numeric_qualification===false,"no actual execution qualification");
  return {schema:"heptatorch.heaviside.declared-literal-count-cascade.review.v1",status:"PASS_COMPLETE_HOSTED_LITERAL_AND_BINDING_REVIEW",proof:proofPin,complete_checks:checks,check_count:checks.length,whole_files:[...seen.values()],whole_file_count:seen.size,whole_bytes:[...seen.values()].reduce((n,p)=>n+p.bytes,0),runtime_files:175,runtime_python:94,runtime_bytes:W.full_file_bytes,cold_files:129,cold_python:61,original_lazy_declared_counts:[4,1,1],full_forward_inverse:true,changed_runtime_registry_entries:changed,actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false};
}
