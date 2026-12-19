function reviewSaved6BodyPublication(input,publication,U){
 const checks=[];function ok(v,label,detail){const r={label,pass:!!v};if(detail!==undefined)r.details=detail;checks.push(r);if(!v)throw Error("Saved6 body source review: "+label);}
 function sort(v){if(Array.isArray(v))return v.map(sort);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])]));return v;}
 const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
 const ns=publication.namespace+"/",oldns="tools/saved6_native22_application_manifest_receive_v1/",files=publication.complete_files;
 const source=files[ns+"receive.py"],contract=JSON.parse(files[ns+"source-contract.json"]),lock=JSON.parse(files[ns+"source-lock.json"]),wf=JSON.parse(files[publication.workflow]),oldwf=JSON.parse(input.complete_original_workflow);
 function definitions(raw){const starts=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)];return Object.fromEntries(starts.map((m,i)=>[m[1],raw.slice(m.index,i+1<starts.length?starts[i+1].index:raw.indexOf('\nif __name__',m.index)>=0?raw.indexOf('\nif __name__',m.index):raw.length).replace(/\n+$/,"\n")]));}
 const defs=definitions(source),olddefs=definitions(input.complete_original_driver);
 const expected=["need","identity","pairs","parse","stable","dump","write","module","source_admission","metadata","official","selection_plan","original_member_within_limit","fixed_selection_source","select_window","archive","planned_parts","emit_planned_parts","export_paths","export_failed_window_diagnostic","export_window","verify_sources","main"];
 ok(same(Object.keys(defs),expected),"all23 complete driver definitions in exact order");
 const preserved=["identity","pairs","parse","stable","dump","write","module","metadata","official","selection_plan","verify_sources"];
 for(const n of preserved)ok(defs[n]===olddefs[n],"whole preserved original definition "+n);
 for(const [path,pin]of Object.entries(lock.files))ok(typeof files[path]==="string"&&same(U.identity(files[path]),pin),"entire locked source bytes "+path);
 ok(Object.keys(lock.files).length===32&&Object.keys(files).length===34,"source-lock exact32 and full34 roster");
 for(const leaf of ["archive_xz.py","original_zip_receiver.py","original_download.py"])ok(files[ns+leaf]===input.complete_original_sources[oldns+leaf],"complete existing decoder unchanged "+leaf);
 const clauses=[
  ["source_admission",'compile(raw,str(ROOT/name),"exec",dont_inherit=True,optimize=0)',"all complete fixed Python inputs compile only in future CI"],
  ["source_admission",'fixed_selection_source(contract)',"actual full selection admitted before download"],
  ["source_admission",'controls = dict(ZIP=Z.receiver_controls(),XZ_PAX=X.controls())',"original parser controls remain invoked without alteration"],
  ["source_admission",'len(expected)==47 and expected==contract["expected_staged_inputs"]',"full47 original staged derivation retained"],
  ["source_admission",'whole.hexdigest())==index["whole_log"]==contract["original_complete_log"]',"original complete log EOF binding"],
  ["original_member_within_limit",'if fact["bytes"] <= contract["limits"]["maximum_original_member_bytes"]:',"unchanged default per-member branch"],
  ["original_member_within_limit",'contract["manifest"] == contract["fixed_oversized_original_members_manifest"]',"exception exact whole manifest"],
  ["original_member_within_limit",'original_name in contract["fixed_oversized_original_members"]',"exception exact original path"],
  ["original_member_within_limit",'fact == contract["fixed_oversized_original_members"][original_name]',"exception entire original member identity"],
  ["fixed_selection_source",'original["failed_bounds"]==["original_member_bytes","selected_file_count"]',"both actual original global refusals preserved"],
  ["fixed_selection_source",'identity(encoded)==window["complete_selected_records"]',"whole ordered window list exact Python bytes"],
  ["fixed_selection_source",'cursor==len(records)',"all complete selected population covered"],
  ["select_window",'actual_raw,_=stable(output/"complete-selection-diagnostic.json",contract["fixed_actual_selection"])',"fresh global selection exact original complete identity"],
  ["select_window",'parse(actual_raw)==original==actual',"original and current selection full object equality"],
  ["select_window",'export_failed_window_diagnostic(D,contract,output,window)',"complete fixed diagnostics exported before refusal"],
  ["archive",'stable(zip_path,contract["zip"])==(raw,zip_physical)',"full original ZIP physical reread"],
  ["archive",'manifest["root"]==contract["original_application_root"]',"actual Saved6 original root"],
  ["archive",'X.validate_manifest(manifest,contract["original_file_count"],contract["original_file_bytes"])',"all63024 whole manifest rows"],
  ["archive",'X.inflate_xz(source,destination,contract["archive"],contract["limits"]["maximum_tar_bytes"])',"whole fixed single XZ"],
  ["archive",'X.consume_tar(source,manifest,contract["original_file_count"],contract["original_file_bytes"],',"complete ordinary TAR population bound"],
  ["archive",'saved,physical=stable(output/"selected"/name,rows[name]["identity"])',"each selected materialized file whole manifest reread"],
  ["archive",'identity(saved)==tar["selected_original_rows"][name]["identity"]',"every selected reread equals whole TAR bytes"],
  ["archive",'dict(bytes=tar_count,sha256=tar_hash.hexdigest())==xz["expanded"]',"whole decoded TAR SHA through EOF"],
  ["archive",'source_and_Owner_bytes_received_in_this_profile=False',"no raw source or Owner source claim"],
  ["archive",'actual_native_ELF_bytes_received_in_this_profile=False',"no raw native image claim"],
  ["archive",'application["bounded_declared22_finite_matmul_qualified"] is True',"actual Saved6 bounded result preserved"],
  ["archive",'application["runtime_qualified"] is False',"full runtime qualification not transferred"],
  ["planned_parts",'range(0,max(1,len(raw)),limits["maximum_part_bytes"])',"all file bytes and empty-file original stream"],
  ["planned_parts",'D.binary_chunks(member,part,role)',"unchanged complete12-field codec"],
  ["planned_parts",'len(part)<=limits["maximum_original_stream_bytes"]',"per-stream extent unchanged"],
  ["planned_parts",'all(len(row["encoded"])<=limits["chunk_characters"] for row in chunks)',"all original chunk extents"],
  ["emit_planned_parts",'identity(value)==part["identity"]',"all original raw part identities before export"],
  ["emit_planned_parts",'chunks[0]["compressed_identity"]==part["compressed_identity"]',"whole compressed part identical during emission"],
  ["emit_planned_parts",'cursor==len(raw)',"all complete part ranges cover exact file EOF"],
  ["export_paths",'set(selected_readback)==set(selected)',"selected reread population exact"],
  ["export_paths",'original_name=name[len("selected/"):]',"only selected prefix yields original path"],
  ["export_paths",'raw,physical=stable(output/name,original["identity"])',"exception only after full expected selected bytes read"],
  ["export_paths",'original_name=None',"local reports cannot claim original member exception"],
  ["export_paths",'original_member_within_limit(contract,original_name,identity(raw))',"one shared limit predicate for whole exported bytes"],
  ["export_paths",'inventory_parts,inventory_encoded=planned_parts(D,inventory_raw,prefix+"/inventory",inventory_role,limits)',"whole inventory also uses unchanged bounded parts"],
  ["export_paths",'len(root_raw)<=limits["maximum_part_bytes"]',"one full bounded inventory root"],
  ["export_paths",'total+len(inventory_raw)+len(root_raw)<=limits["maximum_total_export_bytes"]',"complete raw total includes files inventory root"],
  ["export_paths",'encoded<=limits["maximum_encoded_characters"]',"complete encoded total retained per new window"],
  ["export_paths",'stable(output/inventory_name,identity(inventory_raw))==(inventory_raw,inventory_physical)',"whole inventory unchanged after full emission"],
  ["export_paths",'stable(output/record["path"],record["identity"])==(raw,physical)',"every whole saved file after all its chunks"],
  ["export_paths",'observed==encoded and stable(output/root_name,identity(root_raw))==(root_raw,root_physical)',"total actual encoded characters and root reread"],
  ["export_window",'len(paths)==len(set(paths))==21',"all21 whole window metadata files"],
  ["main",'parser.add_argument("--window",type=int,choices=(0,1,2),required=True)',"one explicit valid window CLI"],
  ["main",'not output.is_relative_to(cache)',"fresh mutually isolated cache/output"],
  ["main",'before==after and before_proof==after_proof',"whole official metadata stable"],
  ["main",'verify_sources(source_inputs)',"executing complete source physical custody retained"],
  ["main",'all_original_report_windows_received=False',"one job cannot claim all windows received"],
  ["main",'original_qualification_recomputed=False',"producer does not rerun qualifier"],
  ["main",'except BaseException as error:',"actual error preserved"],
  ["main",'finally:\n        dump(output/"result.json",result)',"complete success or failure result always persisted"]
 ];
 for(const[n,text,label]of clauses)ok(defs[n].includes(text),label);
 const archive=defs.archive;
 for(const forbidden of ['source_names=["reconstructed-source/aggregate.hepta"]','application["original_failure_reclassified"]','contract["original_source"] for name in source_names'])ok(!archive.includes(forbidden),"no Bool-only requirement "+forbidden);
 const expectedMetadata=["source-admission/report.json","source-admission/controls.json","complete-original-manifest.json","original-archive-readback.json","original-checksums.json","complete-ZIP-readback.json","complete-XZ-readback.json","complete-TAR-readback.json","complete-original-source-binding.json","complete-selected-file-readback.json","complete-selection-diagnostic.json","complete-window-selection.json","complete-official-custody.json"];
 for(const p of expectedMetadata)ok(defs.export_window.includes('"'+p+'"'),"complete export metadata path "+p);
 ok(defs.export_paths.indexOf('encoded<=limits["maximum_encoded_characters"]')<defs.export_paths.indexOf("for row in initial:"),"entire plan bounded before any body payload chunks");
 ok(defs.export_paths.indexOf('stable(output/name,original["identity"])')<defs.export_paths.indexOf("original_member_within_limit(contract,original_name,identity(raw))"),"stable full selected identity precedes exception predicate");
 ok(defs.main.indexOf("source_admission(")<defs.main.indexOf("D.download(")&&defs.main.indexOf("archive(")<defs.main.indexOf("export_window("),"source then download then complete archive then export order");
 const x=definitions(files[ns+"archive_xz.py"]),z=definitions(files[ns+"original_zip_receiver.py"]),d=definitions(files[ns+"original_download.py"]);
 for(const [defs0,name,header]of [[x,"inflate_xz","def inflate_xz(stream, target, expected, maximum):"],[x,"consume_tar","def consume_tar(stream, manifest, expected_count, expected_bytes, selected_names, output=None):"],[x,"validate_manifest","def validate_manifest(manifest, expected_count, expected_bytes):"],[z,"whole_zip","def whole_zip(raw, expected_names, known_pins, maximum, output=None):"],[d,"binary_chunks","def binary_chunks(member, raw, role):"],[d,"download","def download(contract, token, destination):"],[d,"api_json","def api_json(contract, suffix, token, destination):"]])ok(defs0[name].startsWith(header),"complete original callable ABI "+name);
 for(const k of ["selected_original_rows","TAR_bytes","original_file_count","original_file_bytes"])ok(x.consume_tar.includes(k+"="),"actual complete TAR reader output field "+k);
 ok(x.inflate_xz.includes('expanded=dict(bytes=expanded, sha256=outgoing.hexdigest())'),"actual XZ expanded identity shape");
 ok(z.whole_zip.includes('complete_members=complete'),"actual full ZIP complete members output");
 for(const k of ["compressed_identity","encoded","complete_identity","chunk_count"])ok(d.binary_chunks.includes(k+"="),"actual original binary codec field "+k);
 ok(same(wf.permissions,{contents:"read",actions:"read"})&&wf.concurrency["cancel-in-progress"]===false,"same read-only noncanceling workflow policy");
 const job=wf.jobs.receive,steps=job.steps,oldsteps=oldwf.jobs.receive.steps;
 ok(same(job.strategy,{"fail-fast":false,"max-parallel":1,matrix:{window:[0,1,2]}}),"three independent serialized windows with retained failures");
 ok(job["timeout-minutes"]===oldwf.jobs.receive["timeout-minutes"]&&job["timeout-minutes"]===90,"original complete job timeout retained");
 ok(steps.length===oldsteps.length&&steps.length===5,"original five workflow step roles");
 ok(steps[0].uses===oldsteps[0].uses&&steps[3].uses===oldsteps[3].uses,"original full action commit pins");
 ok(steps[0].with["persist-credentials"]===false&&steps[0].with["fetch-depth"]===1&&steps[0].with["sparse-checkout"]===publication.namespace+"\n","only receiver namespace checkout without persistent credentials");
 const pinsMatch=steps[1].run.match(/^expected=(.+)$/m);
 ok(!!pinsMatch,"complete two-input bootstrap literal exists");
 const bootstrap=JSON.parse(pinsMatch[1]);
 ok(same(bootstrap,{[ns+"receive.py"]:U.identity(source),[ns+"source-lock.json"]:U.identity(files[ns+"source-lock.json"])}),"entry and entire lock bootstrap pins exact");
 const literal='${'+'{ matrix.window }}',temp='${'+'{ runner.temp }}';
 ok(steps[2].env.SAVED6_BODY_WINDOW===literal&&steps[2].env.SAVED6_BODY_OUTPUT===temp+"/hia-saved6-native22-reports-window-"+literal&&steps[2].env.SAVED6_BODY_CACHE===temp+"/hia-saved6-native22-reports-cache-window-"+literal,"all exact per-window output/cache/env paths");
 ok(steps[2].env.GH_TOKEN==='${'+'{ github.token }}'&&!steps[2].run.includes("GH_TOKEN"),"token environment retained without command interpolation");
 for(const arg of ["source-lock-sha256","window","output","cache"])ok(defs.main.includes('"--'+arg+'"')&&steps[2].run.includes(" --"+arg+" "),"whole exact CLI argument "+arg);
 ok(steps[2].run.includes("--source-lock-sha256 "+U.identity(files[ns+"source-lock.json"]).sha256),"runtime complete source lock matches current lock");
 ok(steps[3].if==="always()"&&steps[3].with.path===steps[2].env.SAVED6_BODY_OUTPUT+"/","each full attempted output always archived");
 for(const k of ["include-hidden-files","if-no-files-found","retention-days","compression-level"])ok(steps[3].with[k]===oldsteps[3].with[k],"unchanged artifact custody setting "+k);
 ok(steps[3].with.name.endsWith("-window-"+literal)&&steps[4].env.SAVED6_BODY_WINDOW===literal&&steps[4].run.includes("window=int(os.environ['SAVED6_BODY_WINDOW'])"),"artifact identity includes exact originating window");
 ok(steps[4].if===oldsteps[4].if,"original artifact-record condition preserved");
 ok(!/(^|[^A-Za-z0-9_])(subprocess\.|os\.system\s*\(|torch\.|runpy\.)/.test(source),"no application/native/compiler/Torch process entry in receiver");
 ok(source.includes("exec(compile(raw")&&defs.module.includes("spec_from_file_location")&&defs.source_admission.includes('loader("archive_xz")'),"only independently locked trusted parser modules executed");
 const lexical={strings:0,brackets:0,line_comments:0};let quote=null,triple=false,escape=false,comment=false;const stack=[];
 for(let i=0;i<source.length;i++){const c=source[i];
  if(comment){if(c==="\n")comment=false;continue;}
  if(quote){if(escape){escape=false;continue;}if(c==="\\"){escape=true;continue;}if(c===quote){if(triple){if(source.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else quote=null;}else if(c==="\n"&&!triple)throw Error("unterminated ordinary Python source string");continue;}
  if(c==="#"){comment=true;lexical.line_comments++;continue;}
  if(c==="'"||c==='"'){quote=c;triple=source.slice(i,i+3)===c.repeat(3);if(triple)i+=2;lexical.strings++;continue;}
  if("([{".includes(c)){stack.push(c);lexical.brackets++;}
  if(")]}".includes(c)){const expectedChar={")":"(","]":"[","}":"{"}[c];if(stack.pop()!==expectedChar)throw Error("Python source bracket pairing");}
 }
 ok(quote===null&&stack.length===0&&!source.includes("\r")&&!source.includes("\0")&&source.endsWith("\n"),"limited whole-source literal/bracket/EOF lexical scan (not Python compilation)",lexical);
 return {schema:"heptatorch.saved6-native22.report-windows.source-interface-review.v1",status:"PASS_SOURCE_INTERFACE_ONLY",
  complete_driver:U.identity(source),complete_contract:U.identity(files[ns+"source-contract.json"]),complete_lock:U.identity(files[ns+"source-lock.json"]),complete_workflow:U.identity(files[publication.workflow]),
  complete_file_roster:publication.complete_file_roster,complete_preserved_definitions:preserved.map(n=>({name:n,...U.identity(defs[n])})),
  complete_api_abis:["inflate_xz","consume_tar","validate_manifest","whole_zip","binary_chunks","download","api_json"],
  complete_checks:checks,check_count:checks.length,
  original_global_selection_failed_bounds:publication.original_global_selection_failed_bounds,combined_encoded_total:null,combined_32MiB_encoded_bound_passed:null,
  Python_executed:false,parser_controls_executed:false,archive_received:false,whole_application_reports_received:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
