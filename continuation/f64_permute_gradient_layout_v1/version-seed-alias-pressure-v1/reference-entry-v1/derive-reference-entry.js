function deriveSeedAliasReferenceEntry(I,B,H){
 const checks=[];function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error(label);}
 const encode=x=>JSON.stringify(x,null,2)+"\n";
 function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
 function read(p){const raw=B[p.blob_sha];need(typeof raw==="string","whole input "+p.path);const g=H.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(g[k]===p[k],"identity "+p.path+" "+k);return raw;}
 function fn(raw,name){const s=raw.indexOf("def "+name+"(");need(s>=0&&(s===0||raw[s-1]==="\n"),"full function "+name);const m=/\n(?:def |class |if __name__)/g;m.lastIndex=s+1;const n=m.exec(raw);return raw.slice(s,n?n.index+1:raw.length);}
 function steps(raw){return raw.split(/(?=^      - name: )/m).slice(1);}
 need(I.schema==="heptatorch.permute-version.reference-entry-fixed-derivation.v1","fixed derivation schema");
 const outputs={}, inverses=[];
 for(const row of I.literal_outputs){
  const before=read(row.before);let after=before;
  for(let n=0;n<row.edits.length;n++){const e=row.edits[n];need(Number.isSafeInteger(e.offset)&&e.offset>=0,"exact integer offset "+row.role+"/"+n);need(after.slice(e.offset,e.offset+e.before.length)===e.before,"whole forward span "+row.role+"/"+n);after=after.slice(0,e.offset)+e.after+after.slice(e.offset+e.before.length);}
  const actual=H.identity(after);for(const k of ["blob_sha","bytes","sha256"])need(actual[k]===row.after[k],"whole expected after "+row.role+"/"+k);
  let inverse=after;
  for(let n=row.edits.length-1;n>=0;n--){const e=row.edits[n];need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"whole reverse span "+row.role+"/"+n);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
  need(inverse===before,"complete inverse "+row.role);
  outputs[row.role]={pin:row.after,source:after};
  inverses.push({role:row.role,before:{pin:row.before,source:before},after:{pin:row.after,source:after},edits:row.edits,complete_inverse:inverse});
 }
 need(Object.keys(outputs).join(",")==="driver,workflow","two literal output families");
 const oldInputRaw=read(I.original_input),oldInput=JSON.parse(oldInputRaw),entry=I.entry_input;
 const entryRaw=encode(entry),eid=H.identity(entryRaw);for(const k of ["blob_sha","bytes","sha256"])need(eid[k]===I.entry_input_pin[k],"whole entry manifest "+k);
 need(entry.schema==="heptatorch.permute-version.seed-alias-pressure-reference-input.v1","runtime input schema");
 need(entry.population==="seed-alias-pressure"&&entry.population_count===16&&entry.reference_processes===2&&entry.full_actual_case_observations_planned===32,"exact actual observation population");
 need(entry.supervisor_timeout_seconds===oldInput.supervisor_timeout_seconds&&entry.supervisor_timeout_seconds===600,"original per-child600s");
 need(entry.actual_native_execution_requested===false&&entry.Version_candidate_loaded===false&&entry.original_54_cases_and_comparator_modified===false&&entry.numerical_snapshot_prediction_used_as_verdict===false,"no unexecuted qualification");
 need(same(entry.fixed_reference,oldInput.fixed_reference)&&same(entry.original_preparation_donor,oldInput.original_preparation_donor),"original exact wheel and preparation");
 need(same(entry.program,outputs.driver.pin),"exact launched driver");
 const oldRows=new Map(oldInput.files.map(p=>[p.path,p])),rows=new Map(entry.files.map(p=>[p.path,p]));
 need(entry.source_files===23&&rows.size===23&&entry.files.length===23,"unique complete23 runtime sources");
 const retained=[],added=[],removed=[];
 for(const p of entry.files){const old=oldRows.get(p.path);if(old){need(same(old,p),"whole retained input identity "+p.path);retained.push(p);}else added.push(p);read(p);}
 for(const p of oldInput.files)if(!rows.has(p.path))removed.push(p);
 need(retained.length===19&&added.length===4&&removed.length===6,"explicit parent scope19 retained4 added6 removed");
 for(const [role,p] of Object.entries(entry.roles)){need(same(rows.get(p.path),p),"exact role in runtime files "+role);if(!["suite","plan"].includes(role))need(same(p,oldInput.roles[role]),"unchanged actual original role "+role);}
 const pth=entry.actual_private_preparation_dependency;
 need(pth.path==="tools/strict_private_reference_v1/private-site-packages.pth"&&same(rows.get(pth.path),pth.pin),"actual preparation sibling bound");
 need(read(pth.pin)==="../../python3.12/site-packages\n"&&pth.complete_source==="../../python3.12/site-packages\n","whole original pth contents");
 const plan=JSON.parse(read(entry.roles.plan)),suite=read(entry.roles.suite);
 need(plan.cases.length===16&&same(plan.cases.map(c=>c.name),entry.expected_case_names),"whole fixed16 plan names");
 need(plan.actual_fixed_Torch_source_commit===entry.fixed_reference.wheel_source_commit,"actual wheel commit");
 need(suite.includes("parent.permute(tuple(axes))")&&suite.includes("seed_base.permute(tuple(axes))")&&!suite.includes(".permute(*axes)"),"actual explicit tuple including rank0");
 const driver=outputs.driver.source,oldDriver=read(I.literal_outputs[0].before),classDonor=read(I.class_donor);
 for(const name of ["identity","emit_complete_json","fixed","module","complete_error","fresh","main"])need(fn(driver,name)===fn(oldDriver,name),"entire original helper "+name);
 for(const [name,whole] of Object.entries(I.original_classes)){need(classDonor.split(whole).length===2,"exact original actual class "+name);need(driver.split(whole).length===2,"unchanged actual class copied "+name);}
 for(const token of ["supervisor.execute(argv, process_dir, 600, cwd=root)",'for side in ("a", "b"):','saved["stdout_EOF"] is True and saved["stderr_EOF"] is True','saved["termination_method"] == "exact-PID-starttime-and-pidfd-signals"','context["private"].read(','"original_eleven_checks_unchanged"','emit_complete_json("collector-complete-report"'])need(driver.includes(token),"original actual boundary "+token);
 const originalTail=fn(oldDriver,"validate_child");const a=originalTail.indexOf('    context["adapter"].recorded_inputs');need(a>=0&&fn(driver,"validate_child").endsWith(originalTail.slice(a)),"entire original private11 full readback tail");
 const workflow=outputs.workflow.source,oldWorkflow=read(I.literal_outputs[1].before),oldSteps=steps(oldWorkflow),newSteps=steps(workflow);
 need(oldSteps.length===8&&newSteps.length===8,"actual8 workflow steps");
 for(const n of [2,3,5])need(oldSteps[n]===newSteps[n],"whole original preparation/readback step"+(n+1));
 const paths=[I.workflow_path,...entry.files.map(p=>p.path),I.entry_input_pin.path];
 const expectedPaths=paths.map(p=>"      - '"+p+"'\n").join("");
 const expectedSparse=paths.map(p=>"            /"+p+"\n").join("");
 need(paths.length===25&&new Set(paths).size===25,"exact25 entry trigger and checkout paths");
 need(workflow.includes(expectedPaths)&&workflow.includes(expectedSparse),"full runtime23 input and YAML exact checkout and triggers");
 need(workflow.includes("          manifest_pin = "+JSON.stringify(I.entry_input_pin)+"\n"),"complete input preflight tuple");
 need(workflow.includes("            --input-sha256 "+I.entry_input_pin.sha256+" \\\n"),"actual CLI fixed input SHA256");
 need(workflow.includes("python3.12 -I -S -B "+entry.program.path+" collect \\\n"),"real fixed driver CLI");
 need(workflow.includes('timeout-minutes: 30')&&workflow.includes('exit "\u0024{original_pipeline_status[0]}"'),"original job deadline and process verdict");
 need(workflow.includes('private_eleven')===false&&workflow.includes('["original_eleven_checks_unchanged"] is True'),"actual custody field spelling");
 need(workflow.includes('include-hidden-files: true')&&workflow.includes('compression-level: 0')&&workflow.includes('if-no-files-found: error'),"complete artifact retention");
 outputs.input={pin:I.entry_input_pin,source:entryRaw};
 inverses.push({role:"input",before:{pin:I.original_input,source:oldInputRaw},after:outputs.input,whole_literal_forward:{offset:0,before:oldInputRaw,after:entryRaw},complete_inverse:oldInputRaw,retained,added,removed});
 return{schema:"heptatorch.permute-version.reference-entry-complete-generation.v1",status:"PASS_SOURCE_DERIVATION_ONLY",outputs,complete_forward_inverse:inverses,checks,check_count:checks.length,original_unchanged_helpers:7,original_unchanged_classes:2,original_unchanged_workflow_steps:[3,4,6],runtime_sources:entry.files,reference_processes:2,actual_case_observations_planned:32,actual_CPython:false,actual_Torch:false,actual_native:false,numerical_snapshot_prediction_used_as_verdict:false,original_54_cases_and_comparator_modified:false};
}
