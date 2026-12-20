function reviewLocalGradientWarningRepair(input, output, audit, U) {
  "use strict";
  const checks=[];
  function need(ok,label){if(!ok)throw new Error(label);checks.push(label);}
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b), id=raw=>U.identity(raw);
  const core=JSON.parse(input.complete_sources.core_candidate), files=output.complete_production_files;
  const all=input.complete_sources, policy=input.complete_policy;
  need(output.status==="PASS_SOURCE_GENERATION_AND_COMPLETE_INVERSES_ONLY"
      && output.Python_executed===false&&output.Torch_executed===false
      && output.native_executed===false&&output.actual_reference_qualified===false,"SOURCE-only construction scope");
  need(Object.keys(files).length===15&&output.complete_transforms.length===15,"entire15-production population");
  for(const [role,raw] of Object.entries(audit.complete_sources))
    need(same(id(raw),audit.identities[role]),"complete independent source input "+role);
  const log=audit.complete_sources.actual_log;
  need(same(id(log),policy.complete_original_log),"entire original actual log identity");
  const warningLines=log.split("\n").filter(line=>line.includes("UserWarning: "+policy.warning_message));
  need(warningLines.length===1&&warningLines[0].includes("reference.py:187:"),"one actually printed original warning");
  need(log.includes("value = objects[action[\"target\"]].grad")
      &&log.includes("PASS_FINITE_PUBLIC_AUTOGRAD_PINNED_REFERENCE")
      &&log.includes("ValueError: clean actual reference process stderr"),"complete real warning, numerical stdout and strict custody failure");
  const body=audit.complete_sources.upstream_tensorbody;
  const start=body.indexOf("  const Tensor& grad() const {");
  const end=body.indexOf("\n  }",start)+4;
  const gradBody=body.slice(start,end);
  need(start>=0&&gradBody.includes("const Tensor& maybe_grad = impl_->grad();")
      &&gradBody.includes("if (!is_leaf() && !retains_grad() && !maybe_grad.defined())")
      &&gradBody.includes("TORCH_WARN(")&&!gradBody.includes("TORCH_WARN_ONCE")
      &&gradBody.includes("return maybe_grad;"),"pinned upstream complete actual public grad definition");
  const cppStrings=[...gradBody.matchAll(/"([^"\n]*)"/g)].map(x=>x[1]).join("");
  need(policy.warning_message===cppStrings+" (Triggered internally at /__w/pytorch/pytorch/build/aten/src/ATen/core/TensorBody.h:488.)",
      "full fixed C++ warning joins the exact observed build location");
  const exception=audit.complete_sources.upstream_exception,bridge=audit.complete_sources.upstream_warning_bridge;
  need(exception.includes("#define TORCH_WARN(...) _TORCH_WARN_WITH(::c10::UserWarning, __VA_ARGS__);")
      &&exception.includes("#define _TORCH_WARN_ONCE"),"ordinary warning macro remains separate from once-only macro");
  need(bridge.includes('PyErr_WarnEx(map_warning_to_python_type(warning), buf.c_str(), 1)')
      &&bridge.includes('"{} (Triggered internally at {}:{}.)"'),"exact fixed-wheel Python warning bridge respects local filtering");
  const custodian=audit.complete_sources.original_custody;
  need(custodian.includes("if channel=='stderr':require(stream==b'','clean actual reference process stderr')"),
       "complete original custodian still requires empty stderr");
  need(!Object.keys(files).some(path=>path==="tests/pinned_reference_custody.py"
      ||path==="tests/current_runtime_process.py"||path.endsWith(".hepta")||path.endsWith("/tensors.py")),
      "no original custodian, supervisor, HIA or Tensor implementation edits");
  need(core.complete_observer_helper.includes("with warnings.catch_warnings(record=True) as captured:")
      &&core.complete_observer_helper.includes('warnings.simplefilter("always")')
      &&(core.complete_observer_helper.match(/gradient = tensor\.grad/g)||[]).length===1,
      "one real property read inside one local capture");
  const helper=core.complete_observer_helper;
  need(helper.indexOf('event["gradient_access"] = access')<helper.indexOf("try:")
      &&helper.indexOf("finally:")<helper.indexOf('access["complete_warnings"] =')
      &&helper.indexOf('access["complete_warnings"] =')<helper.indexOf("verify_gradient_access(C.need"),
      "complete attempted event and all warnings survive admission refusal");
  need(helper.includes('warnings.filters is previous_filters')
      &&helper.includes('warnings.filters == previous_filter_values')
      &&helper.includes('warnings.showwarning is previous_showwarning')
      &&helper.includes('access["read_returned"] = True')
      &&helper.includes('access["returned_none"] = gradient is None')
      &&helper.endsWith("    return gradient\n"),"actual object return and original warning machinery restored");
  need(!helper.includes('simplefilter("ignore")')&&!helper.includes("filterwarnings")
      &&helper.includes("raise")===false,"no global suppression and no replacement of primary property exceptions");
  const strict=core.complete_policy_source;
  for(const required of[
    'type(value) is bool','access["expected_none"] is expected_none',
    'access["intentional_nonleaf_absence"] is intentional',
    'access["read_started"] is True and access["read_returned"] is True',
    'access["returned_none"] is expected_none',
    'access["callsite"] == dict(filename=filename, lineno=lineno)',
    'len(captured) == (1 if intentional else 0)',
    'message_type="builtins.UserWarning"', 'message=GRADIENT_WARNING_MESSAGE',
    'filename=filename, lineno=lineno, line=None, file=None, source=None'])
      need(strict.includes(required),"strict warning rule "+required);
  const readerHelper=core.complete_reader_helper;
  for(const required of[
    'event["gradient_access"]','access["policy_admitted"] is True',
    'item["complete_fixture_action"].get("id") == action["target"]',
    'definitions[-1]','item["operation"] == "retain_grad"',
    'previous_events[created_at + 1:]','access["target_identity"] == target["tensor_identity"]',
    'requires_grad=target["requires_grad"], retains_grad=retained)'])
      need(readerHelper.includes(required),"independent actual target join "+required);
  const branchRows=[];
  for(const b of [
    {tag:"3777",ref:"tests/public_tensor_autograd_reference_v1",front:"tools/public_tensor_autograd_frontend_v1",
     contract:"reference_contract",fc:"frontend_contract",deriv:"source_derivations",wf:"current_workflow",
     wfPath:".github/workflows/hia-public-tensor-autograd-frontend.yml",fixture:"fixture",cases:32,actions:408,captures:220,grads:77},
    {tag:"3908",ref:"tests/public_tensor_autograd_main3908_reference_v1",front:"tools/public_tensor_autograd_main3908_frontend_v1",
     contract:"neg_reference_contract",fc:"neg_frontend_contract",deriv:"neg_source_derivations",wf:"neg_workflow",
     wfPath:".github/workflows/hia-public-tensor-autograd-main3908-frontend.yml",fixture:"neg_fixture",cases:40,actions:508,captures:277,grads:95}
  ]){
    const beforeC=JSON.parse(all[b.contract]),afterC=JSON.parse(files[b.ref+"/source-contract.json"]);
    need(same(afterC.local_gradient_warning_observation,policy),"complete policy contract "+b.tag);
    for(const [key,val]of Object.entries(beforeC))if(key!=="complete_reference_files")
      need(same(afterC[key],val),"unchanged original reference contract field "+b.tag+" "+key);
    const changed=[b.ref+"/reference.py",b.ref+"/read.py",b.ref+"/warning_controls.py"];
    for(const [path,pin]of Object.entries(afterC.complete_reference_files)){
      if(changed.includes(path))need(same(pin,id(files[path])),"complete current reference pin "+path);
      else need(same(pin,beforeC.complete_reference_files[path]),"original reference source pin retained "+path);
    }
    need(Object.keys(afterC.complete_reference_files).length===Object.keys(beforeC.complete_reference_files).length+1,
      "one new non-Torch control file "+b.tag);
    for(const [name,kind]of[["reference.py","reference"],["read.py","read"]]){
      const row=core.complete_core_derivations[b.tag][kind],path=b.ref+"/"+name;
      need(row.complete_after===files[path]&&same(id(row.complete_before),beforeC.complete_reference_files[path]),
        "whole source before and after "+path);
      let reverse=row.complete_after;
      for(const edit of [...row.complete_edits].reverse()){
        need(reverse.slice(edit.offset,edit.offset+edit.after.length)===edit.after,"complete source inverse coordinate "+path);
        reverse=reverse.slice(0,edit.offset)+edit.before+reverse.slice(edit.offset+edit.after.length);
      }
      need(reverse===row.complete_before,"whole original numerical and lifetime program restored "+path);
      need(row.complete_edits.length===(kind==="reference"?4:6),"only four observer or six reader edits "+path);
      need(files[path].includes(core.complete_policy_source),"identical complete strict source policy "+path);
    }
    const observer=files[b.ref+"/reference.py"],reader=files[b.ref+"/read.py"];
    need(observer.includes('value = observed_gradient(objects[action["target"]], event, action)')
        &&observer.includes('C.need(value is None, "actual absent reference gradient")')
        &&observer.includes('C.need(value is not None, "actual reference gradient")'),
        "actual property result still passes all original absence and presence checks "+b.tag);
    need(observer.includes('C.need(objects[action["target"]].grad is objects[action["existing"]]')
        &&observer.includes('if value.is_leaf and value.requires_grad'),
        "old same-wrapper and leaf binding reads unchanged "+b.tag);
    need(reader.includes('custodian.read(c.ROOT, reference, execution, report, reads.bind,')
        &&reader.includes('len(qualification["original_checks"]) == 11')
        &&reader.includes('gradient_accesses.append(read_gradient_access(c, event, action,')
        &&reader.includes('complete_gradient_accesses=gradient_accesses')
        &&reader.includes('intentional_nonleaf_warnings=sum(len(row["complete_warnings"]) for row in gradient_accesses)'),
        "all original custody and every complete warning event retained "+b.tag);
    const fixture=JSON.parse(audit.complete_sources[b.fixture]);
    need(same(id(audit.complete_sources[b.fixture]),beforeC.fixture)
        &&fixture.cases.length===b.cases
        &&fixture.cases.reduce((n,c)=>n+c.actions.length,0)===b.actions
        &&fixture.cases.reduce((n,c)=>n+c.actions.filter(a=>a.expected!==undefined&&a.expected!==null).length,0)+2===b.captures,
        "complete unchanged fixture population "+b.tag);
    let gradCount=0;const intended=[];
    for(const test of fixture.cases){
      const values={};
      for(const [ordinal,action]of test.actions.entries()){
        if(action.op==="retain_grad"){
          need(values[action.target]!==undefined,"prior target of retained gradient in frozen fixture");
          if(!values[action.target].leaf)values[action.target].retained=true;
        }
        if(action.op==="grad"){
          gradCount++;const target=values[action.target];
          need(target!==undefined,"whole fixture has preceding gradient target "+b.tag+" "+test.name+" "+ordinal);
          if(action.expected===null&&!target.leaf&&target.requires&&!target.retained)
            intended.push({case:test.name,ordinal,target:action.target,complete_fixture_action:action});
        }
        if(action.id&&action.expected!==undefined&&action.expected!==null)
          values[action.id]={leaf:action.op==="create"||action.op==="grad"||!action.expected.requires_grad,
             requires:action.expected.requires_grad,retained:false};
      }
    }
    need(gradCount===b.grads&&same(intended.map(x=>[x.case,x.ordinal,x.target]),[
      ["matmul_original_rank2_triple_and_refusals",9,"m"],
      ["matmul_original_rank2_triple_and_refusals",10,"y"],
      ["matmul_original_rank2_triple_and_refusals",11,"third"]]),"three deliberate fixed-fixture unretained absence reads "+b.tag);
    const beforeD=JSON.parse(all[b.deriv]),afterD=JSON.parse(files[b.front+"/source-derivations.json"]);
    if(b.tag==="3777"){
      for(const [key,value]of Object.entries(beforeD))if(key!=="complete_file_derivations")
        need(same(afterD[key],value),"entire existing3777 derivation field retained "+key);
      for(const [path,row]of Object.entries(beforeD.complete_file_derivations)){
        if(path==="tests/public_tensor_autograd_reference_v1/reference.py"||path==="tests/public_tensor_autograd_reference_v1/read.py"){
          const next=afterD.complete_file_derivations[path];
          need(next.complete_parent===row.complete_parent
              &&same(next.complete_edits.slice(0,row.complete_edits.length),row.complete_edits),
              "every historical source edit and parent body retained "+path);
        }else need(same(afterD.complete_file_derivations[path],row),"unmodified full history row "+path);
      }
    }else{
      for(const[key,value]of Object.entries(beforeD))if(key!=="current3908_integration")
        need(same(afterD[key],value),"entire existing3908 derivation field retained "+key);
      for(const[key,value]of Object.entries(beforeD.current3908_integration))if(key!=="complete_file_rebindings")
        need(same(afterD.current3908_integration[key],value),"current3908 ABI, journal, getw and neg evidence retained "+key);
      const rows=beforeD.current3908_integration.complete_file_rebindings;
      for(const[path,row]of Object.entries(rows)){
        const next=afterD.current3908_integration.complete_file_rebindings[path];
        if(path==="tests/public_tensor_autograd_reference_v1/reference.py"||path==="tests/public_tensor_autograd_reference_v1/read.py")
          need(next.complete_parent===row.complete_parent&&same(next.parent_identity,row.parent_identity)
              &&same(next.complete_edits.slice(0,row.complete_edits.length),row.complete_edits),"whole neg afterimage extends original rebinding "+path);
        else need(same(next,row),"all other3908 rebindings unchanged "+path);
      }
    }
    const beforeF=JSON.parse(all[b.fc]),afterF=JSON.parse(files[b.front+"/contract.json"]);
    for(const[key,value]of Object.entries(beforeF))if(!["production_files","reference_contract","source_derivations","planned_reference"].includes(key))
      need(same(afterF[key],value),"entire original frontend contract field unchanged "+b.tag+" "+key);
    const expectedPlan=JSON.parse(JSON.stringify(beforeF.planned_reference));
    expectedPlan.reference_contract=id(files[b.ref+"/source-contract.json"]);
    need(same(afterF.planned_reference,expectedPlan),"only source identity changes in full planned reference "+b.tag);
    need(same(afterF.reference_contract,expectedPlan.reference_contract)
        &&same(afterF.source_derivations,id(files[b.front+"/source-derivations.json"])),"all whole derived contracts join "+b.tag);
    for(const[path,pin]of Object.entries(afterF.production_files)){
      if(Object.hasOwn(files,path))need(same(pin,id(files[path])),"every affected production whole pin "+path);
      else need(same(pin,beforeF.production_files[path]),"every unaffected production whole pin "+path);
    }
    need(Object.keys(afterF.production_files).length===Object.keys(beforeF.production_files).length+1,"only one added production control source "+b.tag);
    const wf=files[b.wfPath],beforeWF=all[b.wf];
    const finalRows=output.complete_transforms.find(row=>row.path===b.wfPath);
    need(finalRows.complete_edits.length===2,"only source map and source command workflow edits "+b.tag);
    let restored=wf;
    for(const row of [...finalRows.complete_edits].reverse()){
      need(restored.slice(row.offset,row.offset+row.after.length)===row.after,"full workflow inverse coordinate "+b.tag);
      restored=restored.slice(0,row.offset)+row.before+restored.slice(row.offset+row.after.length);
    }
    need(restored===beforeWF,"all original workflow source, stages, argv, resources, custody and always archives restored "+b.tag);
    need(wf.includes(b.ref+'/warning_controls.py \\\n')
        &&wf.indexOf(".tensor-source/"+b.ref+"/warning_controls.py")<wf.indexOf(".tensor-source/"+b.ref.replace("reference_v1","frontend_v1")+"/check.py"),
        "source controls precede original source and native execution "+b.tag);
    branchRows.push({variant:b.tag,fixture:beforeC.fixture,unchanged_cases:b.cases,
      unchanged_actions:b.actions,unchanged_captures:b.captures,all_planned_gradient_reads:gradCount,
      complete_source_derived_intentional_reads:intended,new_actual_warning_count:null,new_actual_Torch_qualification:null});
  }
  const controls=core.complete_source_controls;
  need(controls.includes('ast.get_source_segment(sources["reference.py"].decode("utf-8"), before)')
      &&controls.includes('ast.get_source_segment(sources["read.py"].decode("utf-8"), after)')
      &&controls.includes('exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec",'),
      "finite controls compile exact original production AST nodes with preserved filenames and line numbers");
  for(const name of[
    "leaf-absent","leaf-real-object","deliberate-nonleaf-absent","retained-nonleaf-cleared",
    "retained-nonleaf-real-object","untracked-leaf-absent","missing-warning","warning-on-leaf",
    "wrong-warning-text","wrong-warning-category","duplicate-warning","wrong-callsite",
    "unexpected-real-return","unexpected-warning-for-present-gradient",
    "three-explicit-new-reads","reader-target-identity","reader-target-state",
    "reader-policy-admitted","reader-callsite","original-property-exception"])
    need(controls.includes('"'+name+'"'),"finite planned source control "+name);
  need(controls.includes("caught is original")&&controls.includes("target.actual_property_reads == 1")
      &&controls.includes('stderr.getvalue() == ""')
      &&controls.includes("warnings.filters is prior_filters")
      &&controls.includes('Torch_imported=False, Torch_executed=False')
      &&!/(^|\n)import torch/.test(controls),"exact one-read, primary-exception, stderr and non-Torch controls");
  const sourceWF=files[input.source_control_workflow_path];
  need(sourceWF.includes("max-parallel: 1")&&sourceWF.includes("variant: [main3777, main3908]")
      &&sourceWF.includes("timeout-minutes: 10")
      &&sourceWF.includes("actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803")
      &&sourceWF.includes("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02")
      &&sourceWF.includes('if: always()')
      &&sourceWF.includes('subprocess.run([sys.executable, "-I", "-S", "-B",')
      &&!sourceWF.includes("native.py"),"only the fixed short isolated two-variant source workflow");
  const variants=JSON.parse(sourceWF.match(/^          variants = (\{[^\n]+\})$/m)[1]);
  for(const[variant,row]of Object.entries(variants)){
    need(Object.keys(row.pins).length===6,"all six short source inputs "+variant);
    for(const[path,pin]of Object.entries(row.pins)){
      if(Object.hasOwn(files,path))need(same(pin,id(files[path])),"short workflow current whole pin "+path);
      else{
        const role=path.endsWith("/common.py")?(variant==="main3777"?"reference_common":"neg_reference_common"):(variant==="main3777"?"fixture":"neg_fixture");
        need(same(pin,id(audit.complete_sources[role])),"short workflow unchanged full source "+path);
      }
    }
  }
  return {schema:"heptatorch.public.reference-local-gradient-warning-source-review.v1",
    status:"PASS_COMPLETE_SOURCE_AND_FIXED_UPSTREAM_INTERFACE_ONLY",
    checks,check_count:checks.length,branches:branchRows,
    complete_pinned_upstream_grad_body:gradBody,
    original_actual_printed_warning:warningLines[0],old_actual_reference_qualification:"FAIL_CLEAN_STDERR",
    original_default_filter_count:1,planned_source_controls_per_variant:20,source_controls_executed:false,
    actual_Torch_executed:false,actual_native_executed:false,new_reference_qualification:null,
    full_reference_stderr_custody_unchanged:true,
    complete_output_identities:Object.fromEntries(Object.entries(files).map(([path,raw])=>[path,id(raw)]))};
}
