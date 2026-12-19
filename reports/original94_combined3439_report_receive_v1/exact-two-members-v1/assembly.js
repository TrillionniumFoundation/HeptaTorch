function buildOriginal94ExactMemberException(input,identity){
 "use strict";
 const ns="tools/original94_combined3439_report_receive_v1/",wf=".github/workflows/hia-original94-combined3439-report-receive.yml";
 const old={...input.complete_original_files},parse=JSON.parse,pretty=x=>JSON.stringify(x,null,2)+"\n",checks=[];
 function need(ok,label){if(!ok)throw Error(label);checks.push({label,passed:true});}
 function canonical(x){return Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;}
 function eq(a,b,label){need(JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),label);}
 const dr=parse(input.complete_actual_diagnostic),contract=parse(old[ns+"source-contract.json"]);
 need(input.baseline_commit==="700f5a41abe30a4a30fd15131e2e5ff94a100c35","fixed latest original receiver parent");
 eq(identity(input.complete_actual_diagnostic),{bytes:25875,sha256:"a03a6fe1a819e2ba21a22c1d5a14df45e90402bb14ebcaca467d35f4c93a2c64"},"entire actual diagnostic");
 eq(dr.complete_original_inventory_identity,{bytes:4110723,sha256:"8bce46256c600802ad002ce7d9efeb4381fed039bbb1f3e0cd5dcc5c5f34aaa2"},"actual complete manifest identity");
 eq([dr.chosen_file_count,dr.chosen_total_bytes,dr.complete_original_archive_member_count],[100,58186038,7817],"actual whole selection census");
 eq(dr.failed_bounds,["original_member_bytes"],"only actual single-member bound failed");
 eq(dr.unchanged_limits,contract.limits,"complete existing numeric limits");
 need(dr.original_report_bodies_received===false&&dr.native_executed===false&&dr.Torch_executed===false,"actual metadata-only failure scope");
 const selected=new Map(dr.chosen_files.map(r=>[r.path,r.identity]));
 need(selected.size===100,"all actual selected names unique");
 const manifest=dr.complete_original_inventory_identity;
 const members=[
  {path:"original94/a/native94/report.json",identity:{bytes:21778787,sha256:"783b1841680cf6a543dd483f8aaf826cff44b9593ee4601abdb827e1e34f350a"},manifest},
  {path:"original94/b/native94/report.json",identity:{bytes:21778787,sha256:"25dc0bbf34e0edf92f049c25acaf77a0628585feb23d994c207163a51ac044f4"},manifest}
 ];
 for(const r of members)eq(selected.get(r.path),r.identity,"original actual row "+r.path);
 eq(dr.oversized_members,members.map(r=>({identity:r.identity,path:r.path})),"only the two actual oversized reports");
 const derivations={},files={};
 function derive(name,parent,edits){
  let raw=parent;const ledger=[];
  for(const row of edits){
   const before=row.before,after=row.after;need(before.length>0,"nonempty exact edit "+name+":"+row.label);
   const at=raw.indexOf(before);need(at>=0&&raw.indexOf(before,at+1)<0,"unique original context "+name+":"+row.label);
   const prior=identity(raw);raw=raw.slice(0,at)+after+raw.slice(at+before.length);
   ledger.push({label:row.label,start:at,end:at+before.length,candidate_end:at+after.length,before,after,before_whole:prior,after_whole:identity(raw)});
  }
  let a=raw,b=raw;
  for(const e of [...ledger].reverse()){
   need(a.indexOf(e.after)===e.start&&a.indexOf(e.after,e.start+1)<0,"unique full inverse "+name+":"+e.label);
   a=a.replace(e.after,e.before);
   need(b.slice(e.start,e.candidate_end)===e.after,"coordinate inverse context "+name+":"+e.label);
   b=b.slice(0,e.start)+e.before+b.slice(e.candidate_end);
   eq(identity(a),e.before_whole,"whole inverse identity "+name+":"+e.label);
  }
  need(a===parent&&b===parent,"two whole inverses "+name);
  const value={name,original_identity:identity(parent),candidate_identity:identity(raw),complete_original:parent,complete_candidate:raw,complete_edits:ledger,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
  derivations[name]=value;return raw;
 }
 function field(key,value,indent=2){
  return JSON.stringify({[key]:value},null,2).slice(2,-2).split("\n").map(x=>" ".repeat(indent-2)+x).join("\n");
 }
 function setField(key,before,after,indent=2){return{label:key,before:"\n"+field(key,before,indent),after:"\n"+field(key,after,indent)};}
 const scope="Independent read-only profile: default original selected member16MiB unchanged. Only the two exact manifest/path/whole-identity triples named in exact_original_member_size_exceptions may exceed it. Selected total64MiB/count512, total export96MiB, encoded16MiB and complete generated TAR proof64MiB remain unchanged. No prior execution or recovery result is reclassified.";
 const additions={
  manifest,
  exact_original_member_size_exceptions:members,
  exact_member_exception_basis:{diagnostic:input.actual_diagnostic_locator,selected_file_count:dr.chosen_file_count,selected_original_bytes:dr.chosen_total_bytes,original_report_bodies_received:false}
 };
 const append=Object.entries(additions).map(([k,v])=>field(k,v)).join(",\n");
 files[ns+"source-contract.json"]=derive("contract",old[ns+"source-contract.json"],[
  setField("original_manifest_identity_previously_received",false,true),
  setField("limits_scope",contract.limits_scope,scope),
  {label:"only two fixed original report identity exceptions",before:"\n}\n",after:",\n"+append+"\n}\n"}
 ]);
 const cc=parse(files[ns+"source-contract.json"]);
 eq(cc.limits,contract.limits,"every numeric limit unchanged after contract");
 const oldPin="CONTRACT_PIN = "+JSON.stringify(identity(old[ns+"source-contract.json"]));
 const newPin="CONTRACT_PIN = "+JSON.stringify(identity(files[ns+"source-contract.json"]));
 const helper='def original_member_within_limit(contract, name, actual):\n    if actual["bytes"] <= contract["limits"]["maximum_original_member_bytes"]:\n        return True\n    return any(\n        exception["manifest"] == contract["manifest"]\n        and name == exception["path"]\n        and actual == exception["identity"]\n        for exception in contract["exact_original_member_size_exceptions"]\n    )\n\n';
 const known='original_inventory_identity_previously_known=False';
 const knownAfter='original_inventory_identity_previously_known=contract["original_manifest_identity_previously_received"]';
 let driver=old[ns+"receive.py"];
 const driverEdits=[
  {label:"entire revised contract pin",before:oldPin,after:newPin},
  {label:"shared exact original member predicate",before:"def select(contract, rows, D, output):",after:helper+"def select(contract, rows, D, output):"},
  {label:"diagnostic effective original member bound",before:'original_member_bytes=all(table[name]["identity"]["bytes"]<=limits["maximum_original_member_bytes"] for name in selected)',after:'original_member_bytes=all(original_member_within_limit(contract,name,table[name]["identity"]) for name in selected)'},
  {label:"selection exact original manifest identities",before:'and all(table[n]["identity"]["bytes"]<=limits["maximum_original_member_bytes"] for n in selected)',after:'and all(original_member_within_limit(contract,n,table[n]["identity"]) for n in selected)'},
  {label:"actual full manifest pin before selection",before:'    need(len(manifest_raw)<=contract["limits"]["maximum_manifest_bytes"],\n         "whole original archive inventory within unchanged manifest bound")',after:'    need(identity(manifest_raw)==contract["manifest"]\n         and len(manifest_raw)<=contract["limits"]["maximum_manifest_bytes"],\n         "whole fixed original archive inventory within unchanged manifest bound")'},
  {label:"actual export manifest pin",before:'    selected_readback=parse(stable(output/"complete-selected-file-readback.json")[0])',after:'    need(inventory_expected==contract["manifest"],"same full fixed original manifest at export")\n    selected_readback=parse(stable(output/"complete-selected-file-readback.json")[0])'},
  {label:"full readback exact original path and identity at export",before:'        bound=limits["maximum_complete_TAR_proof_bytes"] if name=="complete-TAR-readback.json" else limits["maximum_original_member_bytes"]\n        need(len(raw)<=bound,"whole report size bound without field removal")',after:'        if name=="complete-TAR-readback.json":\n            need(len(raw)<=limits["maximum_complete_TAR_proof_bytes"],\n                 "whole report size bound without field removal")\n        else:\n            need(original_member_within_limit(contract,\n                     name[len("selected/"):] if name.startswith("selected/") else None, identity(raw)),\n                 "whole report size bound or exact original manifest/path/identity exception without field removal")'},
  {label:"diagnostic manifest was actually received",before:known+",complete_TAR_received=False",after:knownAfter+",complete_TAR_received=False"},
  {label:"archive binding manifest was actually received",before:known+",\n        original_inventory_identity_bound_by_fixed_ZIP=True",after:knownAfter+",\n        original_inventory_identity_bound_by_fixed_ZIP=True"}
 ];
 files[ns+"receive.py"]=derive("receive",driver,driverEdits);
 const oldConstruction=parse(old[ns+"source-construction.json"]);
 const header=oldConstruction.complete_header.replace(oldPin,newPin),prefix=header+oldConstruction.complete_copied_functions.join("");
 need(files[ns+"receive.py"].startsWith(prefix),"all original copied bootstrap functions unchanged");
 const literal=files[ns+"receive.py"].slice(prefix.length);
 const extra={complete_exact_member_exception_derivation:{schema:"heptatorch.original94.exact-original-member-exception.derivation.v1",actual_manifest:manifest,actual_two_members:members,complete_actual_diagnostic_identity:identity(input.complete_actual_diagnostic),original_default_and_all_other_limits_unchanged:true,complete_receive_derivation:derivations.receive,original_failure_preserved:true,receiver_executed:false,Python_executed:false}};
 files[ns+"source-construction.json"]=derive("construction",old[ns+"source-construction.json"],[
  setField("complete_header",oldConstruction.complete_header,header),
  setField("complete_new_literal",oldConstruction.complete_new_literal,literal),
  {label:"complete exact exception provenance",before:"\n}\n",after:",\n"+Object.entries(extra).map(([k,v])=>field(k,v)).join(",\n")+"\n}\n"}
 ]);
 const appendix="\n## Actual manifest-bound two-report exception\n\nThe complete actual selection diagnostic is now received: manifest4110723/8bce46256c600802ad002ce7d9efeb4381fed039bbb1f3e0cd5dcc5c5f34aaa2, all7817 inventory rows,100 selected files and58186038 selected bytes. Only the original16MiB single-member bound failed. The fixed report bodies have not yet been received by this amendment.\n\nThe default16MiB member bound stays in place. Exactly original94/a/native94/report.json (21778787 bytes /783b1841680cf6a543dd483f8aaf826cff44b9593ee4601abdb827e1e34f350a) and original94/b/native94/report.json (21778787 bytes /25dc0bbf34e0edf92f049c25acaf77a0628585feb23d994c207163a51ac044f4) may exceed it, and only with that exact manifest identity. Selection applies the shared predicate to the complete original manifest row. Export reapplies it after whole stable byte/physical readback, using the original path only for a selected/ member; every other local file supplies no original path. The generated complete-TAR-readback proof retains its separate64MiB bound.\n\nAll512/count,64MiB selected total,96MiB export total,16MiB encoded,1MiB stream,900000-byte part,16KiB chunk, ZIP/gzip/TAR limits and complete EOF/SHA checks are unchanged. All100 originally selected files, the four original log-pinned report identities,327 source custody pins, original failure and qualification behavior are preserved. No archived code, Python/native/Torch computation or archive download ran while preparing this source amendment.\n";
 files[ns+"README.md"]=derive("readme",old[ns+"README.md"],[{label:"append exact observed selection and finite exception",before:old[ns+"README.md"],after:old[ns+"README.md"]+appendix}]);
 const lock=parse(old[ns+"source-lock.json"]),lockEdits=[];
 for(const filename of ["receive.py","source-contract.json","source-construction.json","README.md"]){
  const path=ns+filename;lockEdits.push(setField(path,lock.files[path],identity(files[path]),4));
 }
 files[ns+"source-lock.json"]=derive("lock",old[ns+"source-lock.json"],lockEdits);
 const workflow=parse(old[wf]),job=workflow.jobs.receive,first=job.steps[1].run,second=job.steps[2].run;
 const ep0={[ns+"receive.py"]:identity(old[ns+"receive.py"]),[ns+"source-lock.json"]:identity(old[ns+"source-lock.json"])};
 const ep1={[ns+"receive.py"]:identity(files[ns+"receive.py"]),[ns+"source-lock.json"]:identity(files[ns+"source-lock.json"])};
 const pre0="expected="+JSON.stringify(ep0),pre1="expected="+JSON.stringify(ep1);
 need(first.includes(pre0),"entire original workflow preflight table");
 const nextFirst=first.replace(pre0,pre1),oldLock=identity(old[ns+"source-lock.json"]).sha256,newLock=identity(files[ns+"source-lock.json"]).sha256;
 need(second.includes("--source-lock-sha256 "+oldLock),"original CLI lock pin");
 const nextSecond=second.replace("--source-lock-sha256 "+oldLock,"--source-lock-sha256 "+newLock);
 files[wf]=derive("workflow",old[wf],[
  {label:"whole entry and lock preflight pins",before:JSON.stringify(first),after:JSON.stringify(nextFirst)},
  {label:"actual entry argument source lock",before:JSON.stringify(second),after:JSON.stringify(nextSecond)}
 ]);
 for(const [name,raw]of Object.entries(files)){
  if(name.endsWith(".json")||name.endsWith(".yml"))need(pretty(parse(raw))===raw,"complete canonical JSON "+name);
 }
 const cnew=parse(files[ns+"source-construction.json"]);
 need(cnew.complete_header+cnew.complete_copied_functions.join("")+cnew.complete_new_literal===files[ns+"receive.py"],"entire executing source generated by runtime construction gate");
 return {schema:"heptatorch.original94.exact-two-report-exception.source-candidate.v1",status:"SOURCE_ONLY_EXACT_MANIFEST_PATH_IDENTITY_EXCEPTIONS",
  complete_files:files,complete_derivations:derivations,complete_shared_python_predicate:helper,complete_exception:members,actual_manifest:manifest,
  complete_checks:checks,checks:checks.length,original_limits:contract.limits,current_limits:cc.limits,
  receiver_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,archived_code_executed:false,refs_modified:false,qualification:"HOLD"};
}