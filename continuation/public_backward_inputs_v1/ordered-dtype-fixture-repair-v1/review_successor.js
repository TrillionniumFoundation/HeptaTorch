async function reviewOrderedDTypeFixture(IO,H,derivationPin){
  const checked=[],files=new Map();
  function need(ok,name){if(!ok)throw Error(name);checked.push(name);}
  function same(a,b){if(typeof a!==typeof b||Array.isArray(a)!==Array.isArray(b))return false;if(a===null||b===null||typeof a!=="object")return a===b;const x=Object.keys(a),y=Object.keys(b);return x.length===y.length&&x.every(k=>Object.hasOwn(b,k)&&same(a[k],b[k]));}
  async function read(p){const raw=await IO.read(p);need(same(H.identity(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole:"+p.path+":"+p.blob_sha);files.set(p.path+"\n"+p.blob_sha,p);return raw;}
  const d=JSON.parse(await read(derivationPin));
  need(d.schema==="heptatorch.public-backward-inputs.ordered-dtype-fixture-derivation.v1","schema");
  const rb=new Map();
  for(const r of d.literal_routes){const before=await read(r.before),after=await read(r.after);let cur=before;for(const e of r.edits){need(Number.isSafeInteger(e.count)&&e.count>0&&e.old&&e.new&&e.old!==e.new&&cur.split(e.old).length-1===e.count,"forward-count:"+r.after.path);cur=cur.split(e.old).join(e.new);}need(cur===after,"whole-forward:"+r.after.path);for(const e of [...r.edits].reverse()){need(cur.split(e.new).length-1===e.count,"inverse-count:"+r.after.path);cur=cur.split(e.new).join(e.old);}need(cur===before,"whole-inverse:"+r.after.path);rb.set(r.after.path,after);}
  need(d.literal_routes.length===2&&d.literal_routes[0].edits.length===1&&d.literal_routes[1].edits.length===1,"two-complete-single-literal-routes");
  need(d.literal_routes[1].edits[0].old==='code = int(getattr(package, spec["dtype"]))'&&d.literal_routes[1].edits[0].new==='code = getattr(package, spec["dtype"]).value',"exact-Enum-value-repair");
  const beforeRaw=await read(d.originals.input),afterRaw=await read(d.successors.input),baseRaw=await read(d.fixed_predecessor.input);
  need(beforeRaw===JSON.stringify(d.input_before,null,2)+"\n"&&afterRaw===JSON.stringify(d.input_after,null,2)+"\n","both-whole-inputs");
  function replay(root,ops,reverse){const v=JSON.parse(JSON.stringify(root));for(const e of reverse?[...ops].reverse():ops){let at=v;for(const k of e.path.slice(0,-1))at=at[k];const k=e.path[e.path.length-1];need(same(at[k],reverse?e.new:e.old),"exact-json-endpoint:"+e.path.join("/"));at[k]=JSON.parse(JSON.stringify(reverse?e.old:e.new));}return v;}
  need(same(replay(d.input_before,d.input_operations,false),d.input_after),"whole-input-forward");
  need(same(replay(d.input_after,d.input_operations,true),d.input_before),"whole-input-inverse");
  const O=d.input_after,B=JSON.parse(baseRaw),allowed=["programs","client_delta","final_tensor","expected_client14","fixed_dependencies","file_count","python_count","complete_file_bytes"];
  need(same(Object.keys(B).filter(k=>!same(B[k],O[k])),allowed)&&same(d.allowed_base_ordered_differences,allowed),"unchanged-eight-base-ordered-differences");
  need(same(Object.keys(O).filter(k=>!Object.hasOwn(B,k)).sort(),["predecessor_controls","predecessor_tensor"]),"exact-original-two-extra-keys");
  need(same(O.predecessor_controls,B.programs.controls)&&same(O.predecessor_controls,d.fixed_predecessor.controls),"complete-fixed-predecessor-control");
  need(same(O.predecessor_tensor,d.input_before.predecessor_tensor),"unchanged-e810-predecessor-tensor");
  need(same(O.programs,d.successors.apply?{apply:d.successors.apply,controls:d.successors.controls}:null),"self-programs");
  const rows=O.fixed_dependencies,names=rows.map(p=>p.path);
  need(rows.length===147&&O.file_count===147&&rows.filter(p=>p.path.endsWith(".py")).length===80&&O.python_count===80,"complete147-and80");
  need(new Set(names).size===147&&same(names,[...names].sort()),"exact-unique-sorted-fixed-closure");
  need(rows.reduce((n,p)=>n+p.bytes,0)===O.complete_file_bytes,"complete-byte-census");
  const bodies=new Map();
  for(const p of rows)bodies.set(p.path,await read(p));
  const J=JSON.parse(bodies.get(O.joint.input.path)),N=JSON.parse(bodies.get(O.none_client.input.path));
  const direct=[...Object.values(O.programs),O.joint.program,O.joint.input,O.none_client.program,O.none_client.input,O.function_packet,O.final_manifest_source,O.client_delta,O.final_tensor,O.predecessor_controls,O.predecessor_tensor,O.new_case_program,O.original_None_case_program,...Object.values(O.new_unit_sources)];
  const union=new Map();
  for(const p of [...direct,...J.fixed_dependencies,...N.files]){need(!union.has(p.path)||same(union.get(p.path),p),"no-conflicting-source-pin:"+p.path);union.set(p.path,p);}
  need(same(rows,[...union.keys()].sort().map(k=>union.get(k))),"same-real-read-all-exact-closure");
  for(const k of ["client_delta","final_tensor","expected_client14","expected_runtime","expected_manifest","function_packet","runtime_counts","new_unit_sources","future_original46_objects","scope"])need(same(O[k],d.input_before[k]),"unchanged-production:"+k);
  need(Object.keys(O.expected_client14).length===14,"complete-unchanged14");
  const ca=rb.get(d.successors.controls.path),aa=rb.get(d.successors.apply.path);
  need(aa.includes('PREFIX = "'+d.successors.apply.path.slice(0,-"apply_repair.py".length)+'"'),"actual-input-self-prefix");
  need(ca.includes("def input_controls(")&&ca.includes("def ordered_target_controls(")&&ca.includes("def client_controls("),"all-original-source-entrypoints");
  need(d.unchanged.original_None_population===108&&d.unchanged.predecessor_input_population===64&&d.unchanged.current_input_population===64&&d.unchanged.ordered_target_population===12&&d.unchanged.current_population===184&&d.unchanged.original_mode1_mutants===6&&d.unchanged.ordered_target_mutants===3,"unchanged-complete-populations");
  return {schema:"heptatorch.public-backward-inputs.ordered-dtype-fixture-hosted-review.v1",status:"PASS_COMPLETE_HOSTED_LITERAL_INPUT_CLOSURE_REPLAY",derivation:derivationPin,checks:checked.length,complete_checks:checked,whole_files:[...files.values()],whole_bytes:[...files.values()].reduce((n,p)=>n+p.bytes,0),current_runtime:{files:147,python:80,bytes:O.complete_file_bytes},actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,full_PyTorch_qualification:false};
}
