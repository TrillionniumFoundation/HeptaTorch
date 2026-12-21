"use strict";
async function reviewMse3991ReportingInterfaces(input,read,U){
 const checks=[],reads=[],raws={},parsed={};
 const need=(v,label,detail)=>{checks.push({label,passed:!!v,...(detail===undefined?{}:{detail})});if(!v)throw Error("MSE public reporting peer: "+label);};
 const order=v=>Array.isArray(v)?v.map(order):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,order(v[k])])):v;
 const equal=(a,b)=>JSON.stringify(order(a))===JSON.stringify(order(b));
 async function take(role,pin){const raw=await read(pin,role);const id=U.identity(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"complete source identity "+role);reads.push({role,pin});raws[role]=raw;return raw;}
 function functions(s){const out={};const starts=[...s.matchAll(/^def (\w+)\(/gm)];for(const m of starts){const h=/\):\n/.exec(s.slice(m.index));if(!h)throw Error("complete fixed Python function header "+m[1]);const bodyStart=m.index+h.index+h[0].length;const tail=s.slice(bodyStart),next=/^[^\s#][^\n]*/m.exec(tail),end=next?bodyStart+next.index:s.length;out[m[1]]=s.slice(m.index,end).trimEnd()+"\n";}return out;}
 for(const [role,pin] of Object.entries(input.inputs))await take(role,pin);
 const fix=JSON.parse(raws.pair_fix),map=JSON.parse(raws.reporting_map),C=JSON.parse(raws.source_contract),oldC=JSON.parse(raws.historical_source_contract),N=JSON.parse(raws.native_contract),D=JSON.parse(raws.reporting_inputs);
 need(fix.complete_rows.length===4,"four pair-fix source bodies");
 const actualRoles={common:"common",reports:"reports",activate:"activate",controls:"controls"};
 const literalRows=[];
 for(const row of fix.complete_rows){
  const actual=raws[actualRoles[row.role]];
  need(actual===row.after.complete_utf8,"entire actual corrected "+row.role);
  need(["blob_sha","bytes","sha256"].every(k=>U.identity(row.before.complete_utf8)[k]===row.before[k]),"entire historical "+row.role);
  let v=row.before.complete_utf8;
  for(const e of row.complete_edits){need(v.slice(e.offset,e.offset+e.before.length)===e.before,"full forward coordinate "+row.role+"/"+e.ordinal);v=v.slice(0,e.offset)+e.after+v.slice(e.offset+e.before.length);}
  need(v===actual,"whole corrected forward "+row.role);
  for(const e of row.complete_edits.slice().reverse()){need(v.slice(e.offset,e.offset+e.after.length)===e.after,"full inverse coordinate "+row.role+"/"+e.ordinal);v=v.slice(0,e.offset)+e.before+v.slice(e.offset+e.after.length);}
  need(v===row.before.complete_utf8,"whole original inverse "+row.role);literalRows.push({role:row.role,edits:row.complete_edits.length,before:U.identity(v),after:U.identity(actual)});
 }
 need(literalRows.reduce((n,r)=>n+r.edits,0)===5,"only five declared pair-fix edits");
 const match=/^SOURCE = (\{[^\n]+\})$/m.exec(raws.common);need(!!match,"complete common SOURCE literal");
 const source=JSON.parse(match[1]),oldCommon=fix.complete_rows.find(r=>r.role==="common").before.complete_utf8,oldSource=JSON.parse(/^SOURCE = (\{[^\n]+\})$/m.exec(oldCommon)[1]);
 need(equal(Object.keys(source).sort(),["bytes","sha256"]),"corrected SOURCE is exactly the producer pair");
 need(equal(source,C.source)&&equal(source,N.candidate_source),"actual source/native pairs match the common");
 need(equal(C.complete_source_identity,map.source)&&equal(source,{bytes:map.source.bytes,sha256:map.source.sha256}),"complete logical identity remains separately bound");
 const models=[{name:"old-common-versus-actual-producer",got:equal(oldSource,C.source),expected:false},{name:"old-common-versus-pair-of-runtime",got:equal(oldSource,{bytes:source.bytes,sha256:source.sha256}),expected:false},{name:"corrected-common-versus-runtime-pair",got:equal(source,{bytes:source.bytes,sha256:source.sha256}),expected:true}];
 for(const m of models)need(m.got===m.expected,"explicit NON_NATIVE schema model "+m.name);
 const commonPin=U.identity(raws.common);
 for(const role of ["reports","activate","controls"])need(raws[role].includes(commonPin.sha256),"new common whole SHA bound in "+role);
 const SF=functions(raws.source_checker),LF=functions(raws.lineage),OL=functions(raws.historical_lineage),OS=functions(raws.historical_source_checker);
 const stableL=Object.keys(OL).filter(n=>LF[n]===OL[n]);
 need(Object.keys(OL).length===26&&Object.keys(LF).length===27&&stableL.length===24,"24 original lineage bodies remain equal excluding separating blank lines");
 need(equal(Object.keys(LF).filter(n=>LF[n]!==OL[n]),["load_reporting_parent","execute_parent","validate_three_layer_source_report"]),"only loader and two reporting body successors");
 for(const key of ["load_parent","complete_inverse","compare_complete_source_reports","compare_fields","compare_input_maps"])need(typeof LF[key]==="string"&&LF[key]===OL[key],"original complete ancestry/math body "+key);
 const restored=JSON.parse(raws.source_contract),correction=restored.reporting_successor;
 delete restored.reporting_successor;restored.lineage=correction.historical_lineage;
 need(JSON.stringify(order(restored),null,2)+"\n"===raws.historical_source_contract,"entire actual current SOURCE contract inverse to CCC1");
 need(equal(correction.historical_source_checker,input.inputs.historical_source_checker)&&equal(correction.historical_lineage,input.inputs.historical_lineage),"explicit historical SOURCE pins retained");
 need(SF.validate_contract.includes('identity(encode(C)) == CONTRACT'),"whole contract identity precedes all reporting declarations");
 need(SF.report_dependencies.includes('encode(restored) == historical_raw')&&SF.report_dependencies.includes('reporting = L.load_reporting_parent(bind, relative, parent)')&&SF.report_dependencies.includes('return L, reporting, parent'),"actual report dependency loader proves inverse and selects reporting successor");
 need(LF.load_reporting_parent.includes('len(proof["edits"]) == 7')&&LF.load_reporting_parent.includes('current == reporting_raw')&&LF.load_reporting_parent.includes('current == historical_raw'),"complete seven-edit forward and inverse before import");
 need(LF.load_reporting_parent.includes('module.validate_contract(parent)')&&LF.load_reporting_parent.includes('module.REPORTING_PARENT_PROOF == REPORTING_PARENT_PROOF["parent_reporting_successor"]'),"full own3963 and nested3960 contract/proof retained");
 const exec=LF.execute_parent;
 need(exec.indexOf("validate_inverse_proof(")<exec.indexOf("original = load_reporting_parent(")&&exec.indexOf("attempt.update(status=\"ENTERED_ONCE\"")<exec.indexOf("returned = original.run(directory)"),"new execution identity recorded after inverse and before exactly one parent run call");
 need(exec.match(/original\.run\(directory\)/g)?.length===1&&exec.includes('need(returned is None and canonical'),"actual parent None return and complete finally report interface");
 need(exec.includes('attempt["complete_report"] = report')&&exec.indexOf('attempt["complete_report"] = report')<exec.indexOf('need(returned is None and canonical'),"complete report is captured before comparison");
 need(exec.includes('complete_original_failure_report_utf8')&&exec.includes('report_capture_secondary')&&exec.includes('complete_traceback=traceback.format_exc()'),"complete original parent failure and secondary capture preserved");
 need(exec.includes('original_two_layer_checker_executed=False')&&exec.includes('explicit_reporting_successor_executed=True')&&exec.includes('original_checker_bytes_unchanged=True'),"no relabeling historical producer execution");
 need(exec.includes('for name, row in report["complete_inputs"].items():')&&exec.includes('{k:getattr(info,k) for k in FIELDS} == row["physical"]'),"all actual parent inputs propagate with original seven-field custody");
 need(SF.run.indexOf("report_dependencies(C,bind)")<SF.run.indexOf("before = dict(facts)")&&SF.run.includes('need(facts == before, "report validation introduces no unchecked source input")'),"all new report dependencies bound before final input snapshot");
 need(SF.compare_complete_source_reports===OS.compare_complete_source_reports,"complete SOURCE comparison body unchanged");
 for(const [role,count] of [["current_source_report",273],["parent3963_source_report",248],["parent3960_source_report",164],["consumer_source_report",24]]){
  const item=D[role];need(item.count===count&&item.files.length===count,"complete exact declared count "+role);
  need(new Set(item.files.map(p=>p.path)).size===count,"complete unique declared paths "+role);
  need(item.files.reduce((n,p)=>n+p.bytes,0)===item.bytes,"complete byte census "+role);
 }
 const current=new Map(D.current_source_report.files.map(p=>[p.path,p]));
 for(const role of ["parent3963_source_report","parent3960_source_report"])need(D[role].files.every(p=>equal(current.get(p.path),p)),"complete parent subset and identities "+role);
 need(D.preparation.repository.count===87&&D.preparation.repository.files.length===87&&D.preparation.generated_input_count===66&&D.preparation.complete_output_count===74,"87 repository66 generated inputs74 native output files");
 need(D.automatic_source_collection.count===75&&D.automatic_source_collection.files[0].path==="consumer/consumer-source-report.json","Aux collection role is the consumer; public artifact substitution is explicit");
 const RF=functions(raws.reports),AF=functions(raws.activate);
 need(RF.hia_report.includes('checker.validate_complete_source_report(value, source, C.source_file)')&&RF.hia_report.includes('previous.hia_report(checker.encode(parent), previous_spec, sets["parent3963_source_report"])'),"new whole report plus strict original3963 delegated validator");
 need(RF.hia_report.includes('sets["parent3960_source_report"]')&&RF.hia_report.includes('rows[name]'),"3960 full input propagation remains checked");
 need(RF.prepared_expected.includes('C.pair(outputs["runtime.hepta"]) == C.SOURCE')&&RF.prepared_expected.includes('repository == expected')&&RF.prepared_expected.includes('== 66'),"prepared source pairs and exact dynamic repository/generated declarations");
 need(RF.preparation_report.includes('ancestor_raw == checker.encode(ancestor["complete_report"])')&&RF.preparation_report.includes('prior3960_raw == checker.encode(prior3960["complete_report"])'),"two entire physical ancestor report files equal nested complete reports");
 need(RF.admit_reports.includes("P.check(args)")&&!RF.admit_reports.includes("P.run(args)"),"actual public SOURCE check entry selected");
 need(AF.exact_artifact_population.includes('"public/source.json"')&&AF.exact_artifact_population.includes("== 75")&&!AF.exact_artifact_population.includes('"consumer/consumer-source-report.json"'),"public75 artifact role differs explicitly from Aux consumer75");
 need(AF.admit.includes("R.admit_reports(")&&AF.consume.includes("R.hia_report(prior")&&AF.consume.includes("R.preparation_report(")&&AF.consume.includes("R.compare_public("),"admit and consume reapply complete report chain");
 need(AF.consume.includes("B.source_admission(active, source_directory, inputs)")&&AF.consume.indexOf("B.source_admission(")<AF.consume.indexOf("os.replace(temporary, target)"),"unchanged native source admission before three-field activation");
 need(AF.consume.includes("C.source_file(installed_template) == template_raw")&&AF.consume.includes("ENTIRE_THREE_FIELD_ACTIVATION_INVERSE"),"immutable package template and full activation inverse retained");
 need(raws.reporting_controls.includes("L, reporting, parent = S.report_dependencies(C,bind)")&&raws.reporting_controls.includes('need(len(rows) == 17')&&raws.reporting_controls.includes("ast.walk(source_run)"),"future17 controls call actual dependency loader and actual run AST");
 need(raws.workflow_generator.includes("current.length===44")&&raws.workflow_generator.includes("original_dtype_steps_whole_unchanged:32")&&raws.workflow_generator.includes("body.length<=21000")&&raws.workflow_generator.includes("quoteLines.length===3"),"workflow generator retains 32 dtype gates and44-step total, run scalar and quote limits");
 return {schema:"heptatorch.mse3991.finite-reporting-and-automatic-program-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACES_FINAL_PUBLIC_METADATA_PENDING",complete_inputs:reads,complete_checks:checks,checks:checks.length,complete_pair_fix_inverse:literalRows,explicit_NON_NATIVE_schema_models:models,whole_lineage_unchanged_functions:stableL,complete_contract_inverse_identity:U.identity(raws.historical_source_contract),actual_declared_counts:map.complete_declared_bind_counts,public_descriptor_requires_explicit_path_sorting:Object.keys(D).filter(k=>D[k]&&Array.isArray(D[k].files)&&D[k].files[0]?.blob_sha).filter(k=>D[k].files.map(p=>p.path).join("\n")!==D[k].files.map(p=>p.path).sort().join("\n")),artifact_scope:{native_outputs:74,Aux_collection:{consumer:1,total:75},public_activation_collection:{public:1,total:75},requires_exact_final_public_descriptor:true},pending:["final public contract and exact independent126 image binding","final activation contract and generated workflow pin closure","actual CPython SOURCE controls and native/Torch execution"],historical_failure_preserved:input.historical_failure,actual_Python_SOURCE_executed:false,actual_CPython:false,actual_native:false,actual_Torch:false,actual_HIA:false,original_log_reads:0,refs_written:false};
}
