async function reviewBackwardRetainNone(input, read, identity) {
  const checks=[], bodies=new Map();
  function need(ok,name){ if(!ok) throw Error(name); checks.push(name); }
  async function whole(pin){
    const key=pin.blob_sha;
    if(!bodies.has(key)){
      const raw=await read(pin),got=identity(raw);
      need(got.blob_sha===pin.blob_sha&&got.bytes===pin.bytes&&got.sha256===pin.sha256,"whole:"+pin.path);
      bodies.set(key,raw);
    }
    return bodies.get(key);
  }
  const I=JSON.parse(await whole(input.input));
  const D=JSON.parse(await whole(I.delta));
  need(I.schema==="heptatorch.public-backward-retain-none.source-input.v1","input schema");
  need(I.files.length===22&&I.file_count===22&&I.python_count===20,"exact22/20 source closure");
  need(I.files.reduce((s,p)=>s+p.bytes,0)===I.full_file_bytes,"complete input byte census");
  const sorted=I.files.map(p=>p.path).slice().sort();
  need(sorted.join("\n")===I.files.map(p=>p.path).join("\n")&&new Set(sorted).size===22,"full ordered unique paths");
  for(const p of I.files)await whole(p);
  for(const p of input.publication)await whole(p);
  const before14={},after14={};
  for(const [name,p] of Object.entries(I.client_before14)){
    before14[name]=await whole(p);after14[name]=before14[name];
    const h=identity(before14[name]);need(JSON.stringify(h)===JSON.stringify(D.before14[name]),"complete before14:"+name);
  }
  after14["heptatorch/_tensor.py"]=await whole(I.after_tensor);
  for(const [name,raw] of Object.entries(after14))
    need(JSON.stringify(identity(raw))===JSON.stringify(D.after14[name]),"complete after14:"+name);
  need(Object.keys(before14).length===14&&Object.keys(after14).length===14,"whole14 population");
  need(D.edits.length===2,"exact two literal production changes");
  let f=before14["heptatorch/_tensor.py"];
  for(const [i,e] of D.edits.entries()){
    need(e.ordinal===i+1&&e.occurrences===1&&f.split(e.before).length===2,"one original production occurrence:"+i);
    f=f.replace(e.before,e.after);
  }
  need(f===after14["heptatorch/_tensor.py"],"whole Tensor complete forward");
  for(const [i,e] of D.edits.slice().reverse().entries()){
    need(f.split(e.after).length===2,"one successor production occurrence:"+i);
    f=f.replace(e.after,e.before);
  }
  need(f===before14["heptatorch/_tensor.py"],"whole Tensor complete inverse");
  for(const name of Object.keys(before14).filter(n=>n!=="heptatorch/_tensor.py"))
    need(before14[name]===after14[name],"other13 identical:"+name);
  for(const [side,raw] of [["before",before14["heptatorch/_tensor.py"]],["after",after14["heptatorch/_tensor.py"]]]){
    const at=raw.indexOf("    def backward("),end=raw.indexOf("\n    def ",at+5);
    need(at>=0&&end>at&&raw.slice(at,end)===D["whole_"+side+"_backward"],"whole backward body:"+side);
  }
  need(D.edits[0].before==='    def backward(self, gradient=None, *, retain_graph=False, create_graph=False):\n'
    &&D.edits[0].after==='    def backward(self, gradient=None, *, retain_graph=None, create_graph=False):\n',"exact signature only");
  need(D.edits[1].before==='        retain = _flag(retain_graph, "retain_graph")\n'
    &&D.edits[1].after==='        retain = 0 if retain_graph is None else _flag(retain_graph, "retain_graph")\n',"strict bool/None conversion only");
  const up=await whole(I.upstream);
  need(up.split("    if retain_graph is None:\n        retain_graph = create_graph\n").length===3,"whole primary upstream two normalization sites");
  const apply=await whole(I.programs.apply),controls=await whole(I.programs.controls);
  for(const s of ["sys.version_info[:2] == (3, 12)","sys.flags.isolated == 1","sys.flags.no_site == 1",
    "read_source_report(A, custody, root, I, input_pin, output)","after, controls = derive_client14(A, custody, root, I)",
    "A.inventory(output) == expected_names",'custody.read(path, A.identity(after[name]), 1 << 20)',
    'actual_HIA=False','actual_Torch=False','native_numeric_qualification=False'])
    need(apply.includes(s),"actual producer/stopped interface:"+s);
  for(const s of ["len(rows) == 108","len(changed) == 12","len(unchanged) == 96","len(mutants) == 5",
    "before = exercise(package)","after = exercise(package)","observed = exercise(package)",
    "packet = wire._encode([command])","len(packet) == 96",
    'original == delta["whole_before_backward"]','current == delta["whole_after_backward"]',
    'error_message"] == "retain_graph must be bool"',"gradients_computed=False",
    "synthetic_boundary_objects=True"])
    need(controls.includes(s),"complete actual SOURCE interface:"+s);
  need(input.scope.actual_CPython===false&&input.scope.actual_HIA===false&&input.scope.actual_Torch===false,
       "hosted review has no runtime qualification");
  return {schema:"heptatorch.public-backward-retain-none.hosted-review.v1",
    status:"PASS_COMPLETE_HOSTED_CLIENT_DERIVATION_ONLY",checks,check_count:checks.length,
    whole_file_count:bodies.size,whole_input_bytes:[...bodies.values()].reduce((s,t)=>s+identity(t).bytes,0),
    input:input.input,entire_before14:D.before14,entire_after14:D.after14,
    complete_production_edits:D.edits,other13_unchanged:true,HIA_changed:false,
    source_population:{before:108,after:108,unchanged:96,changed:12,actual_mutants:5},
    actual_CPython:false,actual_HIA:false,actual_Torch:false,native_numeric_qualification:false,
    full_PyTorch_qualification:false};
}