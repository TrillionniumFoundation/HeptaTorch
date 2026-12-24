async function reviewLazyClassifier(I, read, identify) {
  const checks=[], reads=[], bodies={};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const need=(name,ok)=>{if(!ok)throw Error(name);checks.push({name,passed:true});};
  async function whole(pin){
    const raw=await read(pin),actual=identify(raw);
    need("complete source identity: "+pin.path,same(actual,{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256}));
    reads.push(pin);bodies[pin.path]=raw;return raw;
  }
  const C=JSON.parse(await whole(I.comparison_input));
  for(const pin of C.files) await whole(pin);
  need("eleven unique sorted complete inputs",C.files.length===11&&C.file_count===11
       &&new Set(C.files.map(p=>p.path)).size===11&&same(C.files.map(p=>p.path),C.files.map(p=>p.path).sort()));
  need("six complete Python programs",C.python_count===6&&C.files.filter(p=>p.path.endsWith(".py")).length===6);
  need("complete input byte census",C.full_file_bytes===C.files.reduce((n,p)=>n+p.bytes,0));
  for(const pin of [...Object.values(C.programs),C.derivation,C.ancestor_owner,C.current_owner,
                    C.ancestor_plan,C.current_plan,C.original_Owner_controls])
    need("every role bound in complete input roster: "+pin.path,C.files.some(row=>same(row,pin)));
  const D=JSON.parse(bodies[C.derivation.path]);
  const old=bodies[C.programs.original.path],next=bodies[C.programs.candidate.path];
  need("distinct fixed library identities",same(D.before,C.programs.original)&&same(D.after,C.programs.candidate)
       &&D.before.blob_sha!==D.after.blob_sha);
  const names=raw=>[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)].map(m=>m[1]);
  const fn=(raw,name)=>{const start=raw.indexOf("def "+name+"("),end=raw.indexOf("\ndef ",start+1);
    if(start<0)throw Error("missing "+name);return raw.slice(start,end<0?raw.length:end+1);};
  need("all eighteen original functions retained in order",names(old).length===18&&same(names(old),names(next)));
  for(const name of names(old).filter(n=>n!=="classifier_case"))
    need("complete untouched original function: "+name,fn(old,name)===fn(next,name));
  need("only complete classifier function changes",fn(old,"classifier_case")===D.complete_before_function
       &&fn(next,"classifier_case")===D.complete_after_function
       &&old.replace(D.complete_before_function,D.complete_after_function)===next);
  need("complete original function identity",same(identify(D.complete_before_function),D.complete_before_identity));
  need("complete candidate function identity",same(identify(D.complete_after_function),D.complete_after_identity));
  let changed=D.complete_before_function;
  need("exact three local literal groups",D.edits.length===3);
  for(const [index,e] of D.edits.entries()){
    need("forward occurrence "+index,changed.split(e.old).length-1===e.count);
    changed=changed.split(e.old).join(e.new);
  }
  need("complete function forward",changed===D.complete_after_function);
  for(const [index,e] of [...D.edits].reverse().entries()){
    need("inverse occurrence "+index,changed.split(e.new).length-1===e.count);
    changed=changed.split(e.new).join(e.old);
  }
  need("complete function inverse",changed===D.complete_before_function);
  need("complete module inverse",next.replace(D.complete_after_function,D.complete_before_function)===old);
  const beforeAt=old.indexOf(D.complete_before_function),afterAt=next.indexOf(D.complete_after_function);
  need("all preceding bytes unchanged",old.slice(0,beforeAt)===next.slice(0,afterAt)
       &&same(identify(old.slice(0,beforeAt)),D.unchanged_prefix));
  need("all following bytes unchanged",old.slice(beforeAt+D.complete_before_function.length)
       ===next.slice(afterAt+D.complete_after_function.length)
       &&same(identify(old.slice(beforeAt+D.complete_before_function.length)),D.unchanged_suffix));
  need("original per-instruction bound unchanged",
       D.complete_after_function.includes('steps += 1\n            need(steps <= 20000000, "bounded exact HIA-source control execution")'));
  need("local cache starts inside each case",D.complete_after_function.includes("    parsed_matches, parsed_attributes = {}, {}\n"));
  need("JSON is parsed after original operand lookup",D.complete_after_function.includes(
       'args = [env[name] for name in names.split(",")] if names else []\n            attrs = lazy_attributes(attributes) if attributes else {}'));
  need("mutable JSON retains original decode path",D.complete_after_function.includes(
       "if type(value) is dict and all(type(item) in (str, int, float, bool, type(None))"));
  const oldPlan=JSON.parse(bodies[C.ancestor_plan.path]),plan=JSON.parse(bodies[C.current_plan.path]);
  need("all138 original cases",oldPlan.cases.length===138&&oldPlan.positive_count===27&&oldPlan.fallback_count===111);
  need("all254 current cases",plan.cases.length===254&&plan.positive_count===80&&plan.fallback_count===174);
  need("whole predecessor plan pin",same(plan.predecessor_plan,C.ancestor_plan));
  need("fixed complete source-only domain",same(C.expected_domain,{original:138,current:254,
       original_mutant_refusals:8,complete_original_controls:400,synthetic_positive:4,
       synthetic_refusals:10,synthetic_total:14}));
  const program=bodies[C.programs.compare.path];
  const observer=fn(program,"observe_classifier"),reader=fn(program,"read_complete");
  need("only module-local parsing proxies",observer.includes("library.re = types.SimpleNamespace(fullmatch=fullmatch)")
       &&observer.includes("library.json = types.SimpleNamespace(loads=loads)")
       &&observer.includes("finally:\n        library.re, library.json = original_re, original_json"));
  need("failed JSON attempts counted before original decode",observer.includes(
       "attribute_counts[text] = attribute_counts.get(text, 0) + 1\n        value = original_json.loads(text)"));
  need("retained decoded objects checked after complete execution",observer.includes(
       "all(A.same(value, frozen) for value, frozen in attribute_objects)"));
  need("original mutation literal read from fixed complete program",
       fn(program,"original_mutations").includes("ast.literal_eval(nodes[0].value)")
       &&fn(program,"compare").includes('original_mutations(files[I["original_Owner_controls"]["path"]])'));
  need("fourteen declared parser boundaries",([...fn(program,"boundary_expectations").matchAll(/^        \("[^"]+",/gm)]).length===14);
  need("real first-invalid JSON and missing-operand boundary checks",
       fn(program,"boundary_controls").includes("one actual failed JSON decode")
       &&fn(program,"boundary_controls").includes("operand refusal precedes malformed JSON decoding"));
  need("nested JSON parsed on each visit and fresh case cache",fn(program,"boundary_controls").includes(
       'count("original") == count("candidate") == 3')&&fn(program,"boundary_controls").includes(
       'two invocations have independent identical local parser activity'));
  need("pure stopped read does not rerun classifier",!reader.includes(".classifier_case(")&&!reader.includes("observe_classifier(")
       &&reader.includes("validate_activity(")&&reader.includes("boundary_expectations()"));
  need("all fixed names mutation identities and twelve source facts read after stop",
       reader.includes("complete eight original mutation associations and bytes")
       &&reader.includes("all fourteen exact synthetic boundaries in original order")
       &&reader.includes('set(report["complete_input_custody"]) == expected_inputs'));
  need("complete source texts catalogued without changing any execution",
       fn(program,"pack_observations").includes('rows = copy.deepcopy(observations)')
       &&fn(program,"unpack_observations").includes('A.same(pack_observations(rows), packed)')
       &&fn(program,"main").includes('A.same(unpack_observations(A, packed), observations)'));
  need("whole parser data written compactly under unchanged original writer bound",
       fn(program,"main").includes('separators=(",", ":"), allow_nan=False')
       &&fn(program,"main").includes('A.put(output / name, raw)')
       &&reader.includes('unpack_observations(A, values["parser-observations.json"])'));
  need("run and read modes both explicit",program.includes('choices=("run", "read")')
       &&program.includes('if args.mode == "read":'));
  need("candidate is library-only with no numeric or speed qualification",
       C.scope.library_equivalence_only===true&&C.scope.actual_HIA===false&&C.scope.actual_Torch===false
       &&C.scope.native_qualification===false&&C.scope.performance_improvement_measured===false
       &&C.scope.whole_joint_verifier_equivalence_not_yet_granted===true);
  return {schema:"heptatorch.joint-classifier.lazy-parse.hosted-review.v1",
    status:"PASS_COMPLETE_CONSTRUCTION_REPLAY_ONLY",comparison_input:I.comparison_input,
    complete_whole_reads:reads,whole_file_count:reads.length,whole_file_bytes:reads.reduce((n,p)=>n+p.bytes,0),
    check_count:checks.length,checks,changed_function:"classifier_case",original_function_count:18,
    unchanged_complete_functions:17,literal_groups:3,complete_original_controls:400,synthetic_parser_boundaries:14,
    actual_CPython_executed:false,actual_HIA:false,actual_Torch:false,native_qualification:false,
    whole_joint_verifier_equivalence_granted:false,performance_improvement_measured:false,
    limitations:["Hosted replay verifies complete bytes, literal derivation and construction predicates.",
      "No Python interpreter or model-control execution occurred here.",
      "Actual full verifier profile and real library comparison are still required."]};
}
