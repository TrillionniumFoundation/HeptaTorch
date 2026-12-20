async function buildAbsCalleeOrderRepair(input, readRaw, U, G, capture) {
  const checks=[], reads=[], cache=new Map(), before={}, after={};
  const need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error("Abs callee-order repair: "+label);};
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const pretty=x=>JSON.stringify(x,null,2)+"\n";
  const pin=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
  async function get(p,label){
    if(cache.has(p.blob_sha)){const r=cache.get(p.blob_sha);need(equal(pin(r),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"reused whole pin "+label);return r;}
    const raw=await readRaw(p.blob_sha);
    need(typeof raw==="string","whole UTF8 source "+label);
    need(equal(pin(raw),{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),"whole identity "+label);
    cache.set(p.blob_sha,raw);reads.push({role:label,...pin(raw)});return raw;
  }
  need(input.schema==="heptatorch.abs-callee-order-repair-input.v1","fixed SOURCE input");
  need(input.parent_commit==="ee957d172ada79260f503fca8b7ae1f97c4cdc72","actual Sqrt production parent");
  const p=input.paths;
  need(Object.keys(p).length===8&&new Set(Object.values(p)).size===8,"exact eight production paths");
  for(const [role,path]of Object.entries(p)){
    if(role!=="lineage"){before[path]=await get(input.before[path],"before:"+path);continue;}
    const m=JSON.parse(await get(input.before_lineage_storage,"before lineage manifest"));
    need(equal(m.whole,input.before[path])&&m.parts.length===11,"original complete eleven-part lineage");
    let raw="",offset=0;
    for(let i=0;i<m.parts.length;i++){
      const q=m.parts[i],part=await get(q,"before-lineage-part:"+i);
      need(q.ordinal===i&&q.byte_offset===offset&&q.character_offset===raw.length
        &&q.character_end===raw.length+part.length&&q.bytes<=800000,"ordered whole lineage piece:"+i);
      raw+=part;offset+=q.bytes;
    }
    need(equal(pin(raw),input.before[path]),"whole original lineage reconstructed without aggregate GET");
    before[path]=raw;
  }
  const extensionRaw=await get(input.abs_extension,"unchanged complete Abs source extension");
  const extension=JSON.parse(extensionRaw),hia=extension.complete_current_HIA_source;
  const negRaw=await get(input.neg_source,"unchanged typed signature producer");
  const lineageSource=await get(input.lineage_source,"unchanged complete lineage consumer");
  const checkerSource=await get(input.check_source,"unchanged complete frontend source checker");
  const failedLog=await get(input.actual_failure_log,"complete preserved actual step15 failure log");
  need(failedLog.includes('ValueError: public Tensor: all direct calls, multiplicities and complete typed signature: softmin_protocol_previous_command')
    &&failedLog.includes("getw_source_controls.py")&&failedLog.includes("abs_source.py"),"actual failure and exact source boundary retained");
  need(negRaw.includes('effects = [] if not match.group(4) else sorted(match.group(4).split(","))')
    &&negRaw.includes("return [parameters, results, effects]"),"original complete typed signature semantics");
  need(lineageSource.includes("absolute")&&checkerSource.includes("complete_file_rebindings"),"actual source consumers retained in fixed input");
  const wholeModules={};
  need(hia.complete_selected_module_origins.length===21,"all twenty-one whole original modules");
  for(const q of hia.complete_selected_module_origins)wholeModules[q.path]=await get(q,"unchanged HIA:"+q.path);
  const canon=x=>JSON.stringify(x,Object.keys(x).sort());
  const counts=names=>{const o={};for(const name of names)o[name]=(o[name]||0)+1;return o;};
  function typed(body,name){
    const m=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\([A-Za-z0-9_]+\)\n/.exec(body);
    need(m!==null&&m[1]===name,"complete typed header:"+name);
    return [m[2]?m[2].split(",").map(x=>x.slice(x.lastIndexOf(":")+1)):[],m[3]?m[3].split(","):[],m[4]?m[4].split(",").sort():[]];
  }
  const census=[];
  need(hia.complete_selected_functions.length===92&&new Set(hia.complete_selected_functions.map(x=>x.name)).size===92,"ninety-two unique complete original bodies");
  for(const row of hia.complete_selected_functions){
    const whole=wholeModules[row.module],names=[...row.body.matchAll(/\{"function":"([A-Za-z0-9_]+)"\}/g)].map(x=>x[1]);
    const unique=[...new Set(names)],canonical=[...new Set(names)].sort();
    need(row.body.endsWith("end\n")&&row.original_body_unchanged===true
      &&equal(U.identity(row.body),{bytes:row.bytes,sha256:row.sha256}),"complete original body identity:"+row.name);
    need(Number.isSafeInteger(row.offset)&&row.offset>=0
      &&whole.slice(row.offset,row.offset+row.body.length)===row.body
      &&equal(pin(whole),{blob_sha:row.module_pin.blob_sha,bytes:row.module_pin.bytes,sha256:row.module_pin.sha256}),"whole original module span:"+row.name);
    need(equal(canonical,row.callees),"canonical sorted unique callee metadata:"+row.name);
    need(row.complete_callee_multiplicities.length===unique.length
      &&canon(counts(names))===canon(Object.fromEntries(row.complete_callee_multiplicities)),"all exact multiplicities:"+row.name);
    need(equal(typed(row.body,row.name),row.ABI),"whole typed ABI:"+row.name);
    census.push({name:row.name,calls:names.length,distinct:unique.length,
      original_occurrence_order_matches:equal(unique,row.callees),
      sorted_unique_matches:true,exact_multiplicities_match:true,complete_typed_ABI_matches:true});
  }
  need(census.filter(x=>!x.original_occurrence_order_matches).length===70,"seventy inherited occurrence-order false refusals");
  need(census[0].name==="softmin_protocol_previous_command"&&census[0].calls===113&&census[0].distinct===49
    &&census[0].original_occurrence_order_matches===false,"actual first failing body113/49");
  const ledger=[];
  function edit(path,oldText,newText,label){
    const raw=after[path]===undefined?before[path]:after[path];
    const at=raw.indexOf(oldText);
    need(at>=0&&raw.indexOf(oldText,at+1)<0,"unique edit:"+label);
    const next=raw.slice(0,at)+newText+raw.slice(at+oldText.length);
    need(next.slice(0,at)+oldText+next.slice(at+newText.length)===raw,"complete inverse:"+label);
    ledger.push({path,label,before:pin(raw),after:pin(next),
      character_offset:at,byte_offset:U.identity(raw.slice(0,at)).bytes,
      complete_before_text:oldText,complete_after_text:newText});
    after[path]=next;
  }
  function jsonEdit(path,operation,label){
    const raw=after[path]===undefined?before[path]:after[path],obj=JSON.parse(raw);
    need(pretty(obj)===raw,"lossless whole JSON formatting:"+label);
    operation(obj);const next=pretty(obj);let a=0,b=0;
    while(a<raw.length&&a<next.length&&raw[a]===next[a])a++;
    while(b<raw.length-a&&b<next.length-a&&raw[raw.length-1-b]===next[next.length-1-b])b++;
    edit(path,raw.slice(a,raw.length-b),next.slice(a,next.length-b),label);
    need(after[path]===next,"whole JSON afterimage:"+label);
  }
  edit(p.abs,'list(dict.fromkeys(names)) == row["callees"]','sorted(set(names)) == row["callees"]',"only callee canonical-order expression");
  const helper="def abs_callee_order_regression(c, contract, inputs, previous):\n    \"\"\"Exercise the current source predicate on one whole original HIA body.\"\"\"\n    checker_name = \"tests/public_tensor_autograd_main3908_frontend_v1/abs_source.py\"\n    checker_raw, checker_fact = c.whole(ROOT / checker_name,\n        contract[\"production_files\"][checker_name])\n    inputs[checker_fact[\"path\"]] = checker_fact\n    source = checker_raw.decode(\"ascii\", \"strict\")\n    tree = ast.parse(source, filename=checker_name)\n    selected = [node for node in ast.walk(tree)\n        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)\n        and isinstance(node.func.value, ast.Name) and node.func.value.id == \"c\"\n        and node.func.attr == \"need\" and len(node.args) == 2\n        and isinstance(node.args[1], ast.BinOp) and isinstance(node.args[1].op, ast.Add)\n        and isinstance(node.args[1].left, ast.Constant)\n        and node.args[1].left.value == \"all direct calls, multiplicities and complete typed signature: \"]\n    c.need(len(selected) == 1, \"one complete actual Abs callee/multiplicity/ABI predicate\")\n    predicate = selected[0].args[0]\n    code = compile(ast.fix_missing_locations(ast.Expression(body=copy.deepcopy(predicate))),\n        checker_name + \":callee-order-regression\", \"eval\", dont_inherit=True, optimize=0)\n    extension_raw, extension_fact = c.whole(\n        ROOT / \"tools/public_tensor_autograd_main3908_frontend_v1/abs-extension.json\",\n        contract[\"absolute_value_extension\"][\"source_extension\"])\n    inputs[extension_fact[\"path\"]] = extension_fact\n    rows = c.decode(extension_raw)[\"complete_current_HIA_source\"][\"complete_selected_functions\"]\n    selected_rows = [row for row in rows if row[\"name\"] == \"softmin_protocol_previous_command\"]\n    c.need(len(selected_rows) == 1, \"one complete original softmin source row\")\n    row = selected_rows[0]\n    names = re.findall(r'\\{\"function\":\"([A-Za-z0-9_]+)\"\\}', row[\"body\"])\n    reverse = list(reversed(names))\n    c.need(len(names) == 113 and len(set(names)) == 49 and names != reverse\n           and list(dict.fromkeys(names)) != row[\"callees\"]\n           and sorted(set(names)) == row[\"callees\"],\n           \"the actual failure distinguishes occurrence order from canonical unique order\")\n    wrong_signature = copy.deepcopy(row)\n    c.need(wrong_signature[\"ABI\"][1] == [\"u64\"], \"original complete typed result\")\n    wrong_signature[\"ABI\"][1] = [\"u32\"]\n    cases = [\n        (\"original_call_order\", names, row, True),\n        (\"same_multiset_reversed_call_order\", reverse, row, True),\n        (\"one_original_call_removed\", names[:-1], row, False),\n        (\"changed_complete_typed_result\", names, wrong_signature, False),\n    ]\n    results = []\n    for name, candidate_names, candidate_row, expected in cases:\n        scope = dict(__builtins__={\"sorted\": sorted, \"set\": set, \"list\": list,\n            \"dict\": dict, \"len\": len}, names=candidate_names, row=candidate_row,\n            previous=previous, c=c)\n        actual = eval(code, scope, scope)\n        c.need(type(actual) is bool and actual is expected,\n               \"actual compiled Abs predicate: \" + name)\n        results.append(dict(name=name, expected=expected, actual=actual))\n    return dict(schema=\"heptatorch.public.abs-callee-order-regression.v1\",\n        status=\"PASS_ACTUAL_PREDICATE_ORDER_ACCEPTANCE_AND_EXACT_REFUSALS\",\n        source_checker=c.identity(checker_raw), source_extension=c.identity(extension_raw),\n        body={key: row[key] for key in (\"name\", \"module\", \"offset\", \"bytes\", \"sha256\", \"ABI\")},\n        complete_predicate_source=ast.get_source_segment(source, predicate),\n        original_calls=len(names), distinct_original_calls=len(set(names)),\n        complete_controls=results, complete_control_count=len(results),\n        original_body_and_module_checks_unchanged=True,\n        Python_source_predicate_executed=True, HIA_executed=False,\n        Tensor_executed=False, Torch_executed=False, full_frontend_qualified=False)\n\n\n";
  edit(p.controls,"import argparse\n","import argparse\nimport ast\n","only additional standard-library import");
  edit(p.controls,"def run(args):\n",helper+"def run(args):\n","one actual-AST predicate regression helper");
  edit(p.controls,"    before_input = c.identity(c.canonical(inputs))\n",
    "    abs_order_regression = abs_callee_order_regression(c, contract, inputs, neg_guard)\n    before_input = c.identity(c.canonical(inputs))\n","regression runs after real whole source binding");
  edit(p.controls,"        complete_controls=controls, complete_control_count=len(controls),\n",
    "        complete_controls=controls, complete_control_count=len(controls),\n        abs_callee_order_regression=abs_order_regression,\n","separate result preserves original eleven controls");
  const oldAbs=U.identity(before[p.abs]),newAbs=U.identity(after[p.abs]);
  for(const path of [p.lineage,p.package,p.reference]){
    jsonEdit(path,obj=>{
      need(equal(obj.absolute_value_extension.source_checker,oldAbs),"exact old current checker pin:"+path);
      obj.absolute_value_extension.source_checker=newAbs;
    },"current Abs checker pin:"+path);
  }
  jsonEdit(p.contract,obj=>{
    need(equal(obj.absolute_value_extension.source_checker,oldAbs),"main exact old current checker pin");
    obj.absolute_value_extension.source_checker=newAbs;
    need(equal(obj.source_derivations,U.identity(before[p.lineage])),"main complete old derivation pin");
    obj.source_derivations=U.identity(after[p.lineage]);
    for(const path of [p.abs,p.controls,p.lineage,p.package,p.reference]){
      need(equal(obj.production_files[path],U.identity(before[path])),"main exact prerequisite:"+path);
      obj.production_files[path]=U.identity(after[path]);
    }
  },"complete current contract pin closure");
  const maps=[...before[p.workflow].matchAll(/^(\s*)pins = (\{[^\n]*\})$/gm)].filter(m=>m[2].includes(p.abs));
  need(maps.length===1,"one actual current fifty-six-source workflow map");
  const oldMap=JSON.parse(maps[0][2]),newMap=JSON.parse(maps[0][2]);
  need(Object.keys(oldMap).length===56,"unchanged main source map population56");
  for(const path of [p.abs,p.controls,p.lineage,p.package,p.reference,p.contract]){
    need(equal(oldMap[path],U.identity(before[path])),"main workflow exact before pin:"+path);
    newMap[path]=U.identity(after[path]);
  }
  edit(p.workflow,maps[0][2],JSON.stringify(newMap),"only six current workflow pins");
  const variants=[...before[p.warning].matchAll(/^(\s*)variants = (\{[^\n]*\})$/gm)];
  need(variants.length===1,"one shared warning variants map");
  const oldVariants=JSON.parse(variants[0][2]),newVariants=JSON.parse(variants[0][2]);
  need(equal(oldVariants.main3908.pins[p.reference],U.identity(before[p.reference])),"warning exact old reference pin");
  newVariants.main3908.pins[p.reference]=U.identity(after[p.reference]);
  edit(p.warning,variants[0][2],JSON.stringify(newVariants),"only main3908 warning reference contract pin");
  need(equal(oldVariants.main3777,newVariants.main3777),"complete main3777 variant unchanged");
  const oldLineage=JSON.parse(before[p.lineage]),newLineage=JSON.parse(after[p.lineage]);
  need(Object.keys(oldLineage.current3908_integration.complete_file_rebindings).length===21
    &&equal(oldLineage.current3908_integration.complete_file_rebindings,newLineage.current3908_integration.complete_file_rebindings),
    "all twenty-one historical complete body derivations unchanged");
  need(oldLineage.complete_parent_source_derivations===newLineage.complete_parent_source_derivations,"entire embedded historical derivation preserved");
  for(const path of [p.lineage,p.package,p.reference,p.contract]){
    const old=JSON.parse(before[path]).absolute_value_extension,now=JSON.parse(after[path]).absolute_value_extension;
    for(const key of ["subtraction_parent_source_checker","division_parent_source_checker","square_parent_source_checker","sqrt_parent_source_checker"])
      need(equal(old[key],now[key]),"whole historical checker pin unchanged:"+path+":"+key);
  }
  const fixedTail='               and {name: names.count(name) for name in set(names)} == dict(row["complete_callee_multiplicities"])\n               and len(row["complete_callee_multiplicities"]) == len(set(names))\n               and previous.signature(c, row["name"], row["body"]) == row["ABI"],\n';
  need(before[p.abs].includes(fixedTail)&&after[p.abs].includes(fixedTail),"unchanged full multiplicity and typed ABI conjunction");
  need(after[p.controls].includes("predicate = selected[0].args[0]")&&after[p.controls].includes("ast.Expression(body=copy.deepcopy(predicate))")
    &&after[p.controls].includes("actual = eval(code, scope, scope)"),"CPython regression compiles real production AST, not a copied predicate");
  need(helper.includes('("original_call_order", names, row, True)')
    &&helper.includes('("same_multiset_reversed_call_order", reverse, row, True)')
    &&helper.includes('("one_original_call_removed", names[:-1], row, False)')
    &&helper.includes('("changed_complete_typed_result", names, wrong_signature, False)'),"one bounded regression with two acceptances and two exact refusals");
  need((before[p.controls].match(/^    reject\(/gm)||[]).length===9
    &&(after[p.controls].match(/^    reject\(/gm)||[]).length===9
    &&(before[p.controls].match(/controls\.append\(/g)||[]).length===3
    &&(after[p.controls].match(/controls\.append\(/g)||[]).length===3,"original eleven getw controls and exact refusal calls retained");
  const wfSteps=raw=>{const blocks=[...raw.matchAll(/^    steps:\n/gm)];need(blocks.length===1,"one actual job steps block");return (raw.slice(blocks[0].index).match(/^      -(?: |$)/gm)||[]).length;};
  need(wfSteps(before[p.workflow])===52&&wfSteps(after[p.workflow])===52,"all fifty-two actual main workflow steps unchanged");
  need(wfSteps(before[p.warning])===3&&wfSteps(after[p.warning])===3,"all three shared warning workflow steps unchanged");
  need(after[p.workflow].includes("getw_source_controls.py")
    &&after[p.workflow].includes("python3.12 -I -S -B"),"original isolated CPython source gate executes regression before native");
  for(const path of Object.values(p)){
    let raw=after[path];
    for(const e of ledger.filter(e=>e.path===path).reverse()){
      need(equal(pin(raw),e.after)&&raw.slice(e.character_offset,e.character_offset+e.complete_after_text.length)===e.complete_after_text,"inverse exact coordinate:"+e.label);
      raw=raw.slice(0,e.character_offset)+e.complete_before_text+raw.slice(e.character_offset+e.complete_after_text.length);
      need(equal(pin(raw),e.before),"inverse whole intermediate:"+e.label);
    }
    need(raw===before[path],"entire original source recovered:"+path);
    if(capture)await capture(path,after[path]);
  }
  const production=Object.values(p).map(path=>({path,before:pin(before[path]),after:pin(after[path])}));
  return {schema:"heptatorch.abs-callee-order-repair-source-result.v1",
    status:"PASS_SOURCE_CANONICAL_CALLEE_FIX_AND_COMPLETE_PIN_CLOSURE",
    complete_checks:checks,check_count:checks.length,complete_read_roster:reads,
    complete_production:production,complete_exact_edit_ledger:ledger,
    complete_original92_callee_census:census,
    preserved_actual_failure:input.actual_failure_log,
    regression:{kind:"NON_NATIVE_ACTUAL_CPYTHON_SOURCE_PREDICATE",cases:4,expected:[true,true,false,false],
      original_getw_controls:11,CPython_executed_here:false,actual_CI_required:true},
    scope:{unchanged_API_profile_fixtures_HIA_Owner:true,unchanged_original_case_and_numeric_assertions:true,
      exact_old_step15_failure_preserved:true,original_native_failure_reclassified:false,
      native_executed:false,Torch_executed:false,Python_executed:false,numeric_qualified:false,full_frontend_qualified:false},
    publication_authority:"ROOT_ONLY"};
}
