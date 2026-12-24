async function review(IO, input) {
  const checks = [], whole = new Map();
  function need(ok, label, detail = null) {
    if (!ok) throw new Error(label);
    checks.push({label, pass:true, detail});
  }
  function same(a,b) {
    if (typeof a !== typeof b || a === null || b === null) return a === b;
    if (Array.isArray(a) || Array.isArray(b)) return Array.isArray(a) && Array.isArray(b) &&
      a.length === b.length && a.every((x,i)=>same(x,b[i]));
    if (typeof a === "object") {
      const ka=Object.keys(a).sort(),kb=Object.keys(b).sort();
      return same(ka,kb)&&ka.every(k=>same(a[k],b[k]));
    }
    return a===b;
  }
  const ident = p => ({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
  const count = (r,s) => s ? r.split(s).length - 1 : 0;
  async function read(p) {
    if (whole.has(p.path)) {
      const item=whole.get(p.path);
      need(same(ident(item.pin),ident(p)),"one fixed whole identity "+p.path);
      return item.raw;
    }
    const raw=await IO.read(p);
    need(typeof raw==="string"&&same(IO.identity(raw),ident(p)),"complete whole identity "+p.path);
    whole.set(p.path,{pin:p,raw});
    return raw;
  }
  need(input.schema==="heptatorch.i64-rankn-comparison-client.hosted-input.v1","exact hosted entry schema");
  need(Array.isArray(input.runtime_files)&&input.runtime_files.length===32,"32 fixed runtime files");
  need(new Set(input.runtime_files.map(p=>p.path)).size===32,"unique fixed runtime paths");
  const results=await Promise.allSettled(input.runtime_files.map(p=>IO.read(p)));
  for(let i=0;i<results.length;i++){
    const p=input.runtime_files[i],r=results[i];
    need(r.status==="fulfilled","whole runtime read "+i,r.status==="fulfilled"?ident(p):String(r.reason));
    need(typeof r.value==="string"&&same(IO.identity(r.value),ident(p)),"complete whole identity "+p.path);
    whole.set(p.path,{pin:p,raw:r.value});
  }
  const I=JSON.parse(await read(input.fixed_input));
  need(I.schema==="heptatorch.i64-rankn-comparison-client.input.v1","current source input schema");
  const get=p=>{need(whole.has(p.path),"declared and complete "+p.path);return whole.get(p.path).raw;};
  const D=JSON.parse(get(I.delta)),B=JSON.parse(get(I.parent_input));
  const BD=JSON.parse(get(B.delta)),C=JSON.parse(get(I.existing_source_contract));
  const sourceFiles={...B.source_files,"heptatorch/_tensor.py":B.candidate_tensor};
  need(same(sourceFiles,I.source_files),"all14 current source carriers equal arithmetic successor");
  need(same(BD.after,D.before),"complete baseline fourteen identities equal original arithmetic final");
  need(same(D.parent_input,I.parent_input),"delta exact published parent input");
  need(D.schema==="heptatorch.i64-rankn-comparison-client.literal-delta.v1","comparison delta schema");
  const before={},after={};
  for(const [path,pin]of Object.entries(I.source_files)){
    before[path]=get(pin);after[path]=before[path];
    need(same(IO.identity(before[path]),D.before[path]),"whole parent identity "+path);
  }
  need(Object.keys(before).length===14&&same(Object.keys(D.before).sort(),Object.keys(D.after).sort()),"exact before/after14 roster");
  need(D.routes.length===4,"four complete insertion groups");
  for(let i=0;i<D.routes.length;i++){
    const r=D.routes[i],raw=after[r.file];
    need(same(Object.keys(r).sort(),["file","offset_bytes","before","after","before_identity","after_identity","count"].sort()),"route exact fields "+i);
    need(Number.isSafeInteger(r.offset_bytes)&&r.offset_bytes>=0&&r.count===1&&r.before&&r.after&&r.before!==r.after,"typed single literal route "+i);
    need(same(IO.identity(raw),r.before_identity),"whole route before "+i);
    need(count(raw,r.before)===1&&raw.slice(r.offset_bytes,r.offset_bytes+r.before.length)===r.before,"exact complete original span "+i);
    need(IO.identity(raw.slice(0,r.offset_bytes)).bytes===r.offset_bytes,"UTF8 exact byte offset "+i);
    const out=raw.slice(0,r.offset_bytes)+r.after+raw.slice(r.offset_bytes+r.before.length);
    need(same(IO.identity(out),r.after_identity),"whole route forward "+i);
    need(count(out,r.after)===1&&out.replace(r.after,r.before)===raw,"whole route inverse "+i);
    after[r.file]=out;
  }
  const changed=Object.keys(before).filter(p=>before[p]!==after[p]);
  need(same(changed,["heptatorch/_tensor.py","heptatorch/_functional_binary.py","heptatorch/__init__.py"]),"exact three changed files");
  for(const p of Object.keys(after)){
    need(same(IO.identity(after[p]),D.after[p]),"whole final identity "+p);
    if(I.candidate_sources[p])need(after[p]===get(I.candidate_sources[p]),"full final carrier "+p);
    else need(after[p]===before[p],"whole unchanged file "+p);
  }
  const inverse={...after};
  for(let i=D.routes.length-1;i>=0;i--){
    const r=D.routes[i];need(count(inverse[r.file],r.after)===1,"one reverse source group "+i);
    inverse[r.file]=inverse[r.file].replace(r.after,r.before);
    need(same(IO.identity(inverse[r.file]),r.before_identity),"complete reverse identity "+i);
  }
  for(const p of Object.keys(before))need(inverse[p]===before[p],"complete fourteen-file inverse "+p);
  const T="heptatorch/_tensor.py",F="heptatorch/_functional_binary.py",N="heptatorch/__init__.py";
  const ops=[["eq",1],["ne",2],["lt",3],["le",4],["gt",5],["ge",6]];
  for(const [name,action]of ops){
    need(!new RegExp("^    def (?:__)?"+name+"(?:__)?\\(","m").test(before[T]),"actual old method/operator absent "+name);
    need(!new RegExp("^def "+name+"\\(","m").test(before[F]),"actual old public function absent "+name);
    const method='    def '+name+'(self, other):\n        """Return the native Bool result of an untracked int64 Tensor comparison."""\n        from ._functional_binary import '+name+'\n        return '+name+'(self, other)\n';
    need(count(after[T],method)===1,"exact actual method forwarding "+name);
    need(count(after[T],"    def __"+name+"__(self, other):\n        return self._i64_binary(153, "+action+", other)\n")===1,"exact actual operator forwarding "+name);
    need(count(after[F],"    input, other = _i64_operands(input, other, \""+name+"\")\n    return input._i64_binary(153, "+action+", other)\n")===1,"exact actual public function forwarding "+name);
  }
  need(count(after[T],"    __hash__ = object.__hash__\n")===1&&!before[T].includes("__hash__"),"explicit original object hash retention");
  need(count(after[N],'__all__ += ["eq", "ne", "lt", "le", "gt", "ge"]')===1,"exact six exports");
  function method(raw,name){
    const needle="    def "+name+"(",at=raw.indexOf(needle);
    need(at>=0,"original method present "+name);
    let end=raw.indexOf("\n    def ",at+needle.length);
    const deco=raw.indexOf("\n    @",at+needle.length);
    if(deco>=0&&(end<0||deco<end))end=deco;
    if(end<0)end=raw.length;
    return raw.slice(at,end).trimEnd();
  }
  for(const name of ["_i64_binary","_binary","__bool__","metadata","_metadata_native","_values","to_bytes","tolist","item","_handle","_wrap"]){
    const raw=method(before[T],name);
    need(count(after[T],raw)===1,"complete existing helper body retained "+name);
  }
  need(C.schema==="heptatorch.i64-rankn-comparison-client.existing-source-contract.v1","complete existing-source schema");
  need(C.target_source_commit==="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"&&
       C.observed_legacy_reference_build_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&
       C.same_target_and_reference_commit_claimed===false,"target source and actual legacy oracle versions remain separate");
  need(C.original_HIA_units.length===2&&C.original_HIA_bodies.length===6&&C.upstream_comparison_bodies.length===6,"six complete HIA and six complete upstream boundaries");
  const boundaryFacts=[];
  for(const r of [...C.original_HIA_bodies,...C.upstream_comparison_bodies]){
    const p=r.source||C.upstream_kernel,raw=get(p);
    need(Number.isSafeInteger(r.offset_bytes)&&r.offset_bytes>=0,"typed source boundary offset "+r.name);
    need(raw.slice(r.offset_bytes,r.offset_bytes+r.body.length)===r.body&&count(raw,r.body)===1,"complete original boundary "+r.name);
    need(same(IO.identity(r.body),r.identity),"complete original boundary identity "+r.name);
    need(IO.identity(raw.slice(0,r.offset_bytes)).bytes===r.offset_bytes,"complete original boundary byte offset "+r.name);
    boundaryFacts.push({name:r.name,source:p,offset_bytes:r.offset_bytes,identity:r.identity});
  }
  need(same(C.routes,ops.map(([name,action])=>({name,opcode:153,version:1,action,input_dtype:2,output_dtype:1,output_width:1,method:name,operator:"__"+name+"__"}))),"complete original153 six-action mapping");
  const required=[I.program,I.common,I.parent_input,B.delta,I.parent_controls,I.arithmetic_controls,I.controls,I.delta,I.existing_source_contract,
    ...Object.values(I.candidate_sources),...Object.values(I.source_files),...C.original_HIA_units,C.upstream_kernel,
    C.legacy_native_qualifier,C.legacy_reference_program,C.legacy_cases_program];
  need(required.length===32,"all32 actual runtime file consumers enumerated");
  need(same(required.map(p=>p.path).sort(),input.runtime_files.map(p=>p.path).sort()),"exact current runtime closure without omitted source");
  const app=get(I.program),ctl=get(I.controls);
  for(const fragment of [
    'PREFIX = "continuation/i64_rankn_comparison_client_v1/"',
    "def derive_comparison_client(A, custody, repository, I, before14):",
    "def verify_existing_source_contract(A, custody, repository, pin):",
    'expected_sources["heptatorch/_tensor.py"] = baseline["candidate_tensor"]',
    'A.same(parent_delta["after"], delta["before"])',
    'source = controls.verify(parent, arithmetic, before14, after14, delta)',
    'source["complete_existing_source_contract"] = existing_source',
    'source["current_comparison_SOURCE"]["all_controls"] == 469',
    'source["complete_original_eight_operation_SOURCE"]["all_controls"] == 396',
    'source["complete_original_rankn_arithmetic_SOURCE"]["controls"] == 101',
    'A.same(A.decode(A.encode(source)), source)',
    'sys.version_info[:2] == (3, 12) and sys.flags.isolated',
    'and sys.flags.no_site and sys.dont_write_bytecode',
    'native_numeric_qualification=False',
    'traceback=traceback.format_exc()',
    'raise failure',
    'custody.stable()',
    'compile(wholes[source_pin["path"]], source_pin["path"], "exec", dont_inherit=True, optimize=0)'
  ])need(app.includes(fragment),"actual source apply binding "+fragment);
  for(const fragment of [
    "parent.existing_bodies(before14), parent.existing_bodies(after14)",
    "all(after_bodies.get(key) == value for key, value in before_bodies.items())",
    "len(expected_added) == 18",
    'legacy_before == legacy_after and legacy_after["all_controls"] == 396',
    'arithmetic_before == arithmetic_after and arithmetic_after["controls"] == 101',
    'original = original_boundary(parent, before14)',
    'candidate = exercise(parent, after14, "hia_comparison_candidate")',
    "actual_hash = hash(left)",
    'lookup = {left: "same-object"}',
    "weakref.ref(left)() is left",
    'general_value_container_equivalence_claimed=False',
    "return metadata[key] if key in metadata else original_metadata(value)",
    'value.to_bytes() == b"\\0\\1" and value.tolist() == [False, True]',
    'len(first.native.commands) == 8',
    'expected = (153, 1, action, left._handle, right._handle)',
    'getattr(left, "__" + name + "__")(scalar), NotImplemented',
    'lambda: operation(left, other_class()), sentinel',
    'error is exact',
    "package.Tensor.metadata = source_metadata",
    "actual_HIA_execution=False, actual_Torch=False"
  ])need(ctl.includes(fragment),"actual imported SOURCE interface "+fragment);
  const planned={successful_routes:6*4*4+6+6*5+6,refusals:6*18+6*12+4*12+6*5,
                 Python_fallbacks:6*6+2*6*2+6,Bool_readbacks:6,identity_hash_controls:1};
  planned.all_controls=Object.values(planned).reduce((a,b)=>a+b,0);
  need(planned.all_controls===469&&planned.successful_routes===138&&planned.refusals===258&&planned.Python_fallbacks===66,"complete declared469 SOURCE plan arithmetic");
  need(I.source_requirements.current_comparison_controls===planned.all_controls&&
       I.source_requirements.current_successful_routes===planned.successful_routes&&
       I.source_requirements.current_refusals===planned.refusals&&
       I.source_requirements.Python_fallback_controls===planned.Python_fallbacks&&
       I.source_requirements.Bool_readback_controls===6&&I.source_requirements.identity_hash_control===1,"runtime requirement table matches complete control plan");
  const mstart=ctl.indexOf("    mutations = ("),mend=ctl.indexOf("    rejected = []",mstart);
  need(mstart>=0&&mend>mstart,"complete source mutation table located");
  const table=ctl.slice(mstart,mend);
  const lit=String.raw`(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')`;
  const regexp=new RegExp('\\(('+lit+'),\\s*(FUNCTIONS|TARGET|'+lit+'),\\s*('+lit+'),\\s*('+lit+'),\\s*(ValueError|TypeError)\\)','g');
  function decodeLiteral(s){
    if(s[0]==='"')return JSON.parse(s);
    return s.slice(1,-1).replace(/\\([\\'"nrt])/g,(_,c)=>({n:"\n",r:"\r",t:"\t","\\":"\\","'":"'","\"":"\""})[c]);
  }
  const mutationFacts=[];
  for(const m of table.matchAll(regexp)){
    const label=decodeLiteral(m[1]),path=m[2]==="TARGET"?T:m[2]==="FUNCTIONS"?F:decodeLiteral(m[2]);
    const old=decodeLiteral(m[3]),next=decodeLiteral(m[4]);
    need(count(after[path],old)===1,"unique complete actual mutant site "+label);
    const changed=after[path].replace(old,next);
    need(changed!==after[path],"actual mutated complete source "+label);
    mutationFacts.push({label,path,expected_exception:m[5],source:IO.identity(changed)});
  }
  need(mutationFacts.length===10&&new Set(mutationFacts.map(x=>x.label)).size===10,"all ten actual current source mutation routes");
  need(mutationFacts.find(x=>x.label==="implicit-unhashable-equality").expected_exception==="TypeError"&&
       ctl.includes('"unhashable type: \'Tensor\'" in str(error)'),"hash negative reaches actual Python hash error");
  const report={schema:"heptatorch.i64-rankn-comparison-client.hosted-review.v1",
    status:"PASS_COMPLETE_COMPARISON_SOURCE_IDENTITIES_AND_INTERFACES",
    checks:checks.length,predicates:checks,whole_files:[...whole.values()].map(x=>x.pin),
    whole_file_count:whole.size,whole_bytes:[...whole.values()].reduce((n,x)=>n+x.pin.bytes,0),
    complete_before14:D.before,complete_after14:D.after,complete_forward_inverse_groups:4,
    changed_files:changed,unchanged_files:11,complete_original_boundaries:boundaryFacts,
    complete_actual_mutation_sites:mutationFacts,planned_source_controls:planned,
    original_controls_preserved:{eight_operations:396,rankn_arithmetic:101},
    actual_CPython_executed:false,actual_HIA_executed:false,actual_Torch_executed:false,
    current_native_numeric_qualification:false,full_PyTorch_qualification:false};
  return report;
}
