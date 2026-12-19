function reviewBool25CodeAssociationCandidate(subject, expected, generatorSource, U) {
 const checks=[];function need(v,m){if(!v)throw Error("Bool compile source review: "+m);checks.push(m);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const regenerated=new Function("return ("+generatorSource+");")()(subject,U);
 need(same(regenerated,expected),"entire generator output byte-equivalent object");
 const files=regenerated.complete_files,py=files["compile_associations.py"],contract=JSON.parse(files["contract.json"]);
 need(same(U.identity(py),contract.program),"full executable Python candidate identity");
 const fixedLine=/^FIXED = json.loads\((.*)\)$/m.exec(py);need(!!fixedLine,"one whole embedded fixed input configuration");
 const fixed=JSON.parse(JSON.parse(fixedLine[1]));
 need(fixed.roles.length===4&&contract.required_input_files.length===9,"four complete sources and nine immutable required files");
 function def(raw,name){const start=raw.indexOf("def "+name+"(");need(start>=0,"exact source definition "+name);const tail=raw.slice(start),ends=[...tail.matchAll(/\n(?=def |class |if __name__)/g)];return (ends.length?tail.slice(0,ends[0].index+1):tail).trimEnd()+"\n";}
 const original=expected.complete_original_serializer_function;
 need(subject.complete_basis_source.includes(original)&&py.includes(original)&&subject.complete_basis_source.split(original).length===2&&py.split(original).length===2,"entire original recursive nineteen-field serializer unchanged");
 need(same(U.identity(original),contract.original_serializer.complete_function),"complete original serializer proof identity");
 const tuple=expected.complete_original_fields_tuple;
 need(subject.complete_basis_source.includes(tuple)&&py.includes(tuple)&&same(U.identity(tuple),contract.original_serializer.complete_tuple),"entire original CODE_FIELDS tuple unchanged");
 const semantic=JSON.parse(subject.complete_semantic_receipt),bindings=semantic.complete_source_code_associations.complete_source_bindings;
 for(const row of fixed.roles){
   const o=subject.complete_sources[row.role],binding=bindings.filter(v=>v.role===row.role);
   need(o&&same(U.identity(o.complete_source),row.identity),"whole original source "+row.role);
   need(binding.length===1&&binding[0].original_path===row.original_filename&&same(binding[0].identity,row.identity),"source-owned exact historical co_filename "+row.role);
   need(row.original_filename===subject.original_stage_root+"/"+row.original_relative_path,"complete historical filename path "+row.role);
   const functions=[...o.complete_source.matchAll(/^def ([A-Za-z0-9_]+)\(/gm)].map(v=>v[1]);
   need(same(functions,row.expected_definitions.functions),"whole top-level function inventory "+row.role);
   const classes=[...o.complete_source.matchAll(/^class ([A-Za-z0-9_]+)([^:\n]*):/gm)].map(v=>v[1]);
   need(same(classes,Object.keys(row.expected_definitions.classes)),"whole plain-class inventory "+row.role);
   for(const name of classes){
     const start=o.complete_source.indexOf("class "+name),tail=o.complete_source.slice(start),next=/\n(?=def |class |if __name__)/.exec(tail);
     const body=next?tail.slice(0,next.index):tail,methods=[...body.matchAll(/^    def ([A-Za-z0-9_]+)\(/gm)].map(v=>v[1]);
     need(same(methods,row.expected_definitions.classes[name]),"all original methods "+name);
   }
 }
 const tokens=[
  'compiled = compile(raw, filename, "exec", dont_inherit=True, optimize=0)',
  'sys.implementation.name == "cpython" and tuple(sys.version_info[:3]) == (3, 12, 3)',
  'sys.flags.optimize == 0',
  'original[0]["original_path"] == row["original_filename"]',
  'native["complete_actual_code"]["failure"]',
  'reference["complete_actual_code"]["helper"]',
  'reference["complete_original_observer_code"]',
  'if args.outer_report is not None:',
  'outer["complete_actual_original_code"]["supervisor"]',
  'outer["complete_actual_original_code"]["helper"]',
  'compiled == recorded and canonical(compiled) == canonical(recorded)',
  'read_fixed(path, expected) == (raw, physical)',
  '"full_original_qualification": False',
  '"original116_semantics_replayed": False',
  '"Torch_imported_or_executed": False',
  'need(len(raw) <= 8388608',
  'with (output / "result.json").open("xb")',
  'except BaseException as error:'
 ];
 for(const t of tokens)need(py.includes(t),"complete executable interface "+t);
 need(!/\bexec\s*\(/.test(py)&&!py.includes("importlib")&&!py.includes("subprocess")&&!py.includes("import torch"),"no archived module execution or numerical subprocess");
 need(fixed.outer.identity.bytes===68518546&&fixed.outer.identity.sha256==="b3ec02728fd704450aa56929f8f9abad29aab41e892b83b8eae3bdfdb08cc9cb"&&fixed.outer.whole_plaintext_Git_locator===null,"fourth association awaits exact full existing outer report");
 need(contract.actual_CPython_executed===false&&contract.actual_associations_verified===false&&contract.full_original_qualification===false,"source-only qualification retained");
 need(regenerated.all_four_original_source_bodies_unchanged===true&&regenerated.actual_CPython_executed===false&&regenerated.original_ZIP_reads===0&&regenerated.original116_semantics_replayed===false,"whole source and execution scope");
 return {schema:"heptatorch.bool25.code-associations.finite-source-review.v1",status:"PASS_COMPLETE_CODE_ASSOCIATION_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_output_identities:Object.fromEntries(Object.entries(files).map(([p,r])=>[p,U.identity(r)])),all_original_source_bytes_unchanged:true,independent_CPython_compilation_executed:false,old116_semantics_replayed:false,archive_decoded:false,scope:"Executable compile-only candidate, not actual compilation. Three preserved historical maps can be checked; supervisor and duplicate outer helper need the exact entire application report."};
}