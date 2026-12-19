function deriveTensorJournalIntegration(input,U){
"use strict";
const need=(ok,why)=>{if(!ok)throw Error("Tensor journal integration: "+why);};
const pretty=x=>JSON.stringify(x,null,2)+"\n",clone=x=>JSON.parse(JSON.stringify(x));
const root="tools/public_tensor_frontend_v1",test="tests/public_tensor_frontend_v1";
const tensor=root+"/package/heptatorch/tensors.py",profile=root+"/package/heptatorch/profiles/tensor_f32_main3777_v1.json";
const modulePath=root+"/package/heptatorch/_tensor_journal.py",contractPath=root+"/contract.json",wfPath=".github/workflows/hia-public-tensor-frontend.yml";
const old=input.complete_parent_files,files={...old},edits=[],added=[];
need(Object.keys(old).length===17,"all seventeen complete current parent files");
const contract=JSON.parse(old[contractPath]),spec=JSON.parse(old[profile]);
for(const [path,pin] of Object.entries(contract.production_files))need(JSON.stringify(U.identity(old[path]))===JSON.stringify(pin),"complete original production "+path);
need(U.identity(input.complete_journal_source).sha256===input.journal_origin.sha256&&U.identity(input.complete_journal_source).bytes===input.journal_origin.bytes,"complete independently published journal module");
function edit(path,before,after,reason){
 const raw=files[path];need(typeof raw==="string"&&before!==after&&raw.split(before).length===2,"unique whole edit "+reason);
 const at=raw.indexOf(before),next=raw.slice(0,at)+after+raw.slice(at+before.length);
 need(next.slice(at,at+after.length)===after&&next.slice(0,at)+before+next.slice(at+after.length)===raw,"complete coordinate inverse "+reason);
 edits.push({path,reason,character_offset:at,before_byte_offset:U.utf8(raw.slice(0,at)).length,before,after,input:U.identity(raw),output:U.identity(next)});
 files[path]=next;
}
function whole(path,after,why){edit(path,files[path],after,why);}
function method(raw,name){
 const marker="    def "+name+"(",start=raw.indexOf(marker);need(start>=0&&raw.indexOf(marker,start+marker.length)<0,"one complete Runtime method "+name);
 let end=raw.indexOf("\n    def ",start+1);if(end<0)end=raw.length;
 return raw.slice(start,end+1);
}
const journalPin=U.identity(input.complete_journal_source),newSpec=clone(spec);
need(Object.keys(spec.helper_sources).length===4&&!spec.helper_sources.journal,"four complete unchanged original helpers");
newSpec.helper_sources.journal={path:"_tensor_journal.py",identity:journalPin,origin:{path:input.journal_origin.path,commit:input.journal_publication,blob_sha:input.journal_origin.blob,...journalPin}};
newSpec.request_journal={schema:"heptatorch.public.tensor-request-log.v1",events:"request-events.jsonl",live_state:"runtime-state.json",immutable_admission:"admission.json",complete_terminal_report:"runtime.json",original_final_request_array_preserved:true,complete_original_Session_unchanged:true};
whole(profile,pretty(newSpec),"add one complete source-owned journal helper with original source/native/domain unchanged");
edit(tensor,"_SPEC = "+JSON.stringify(U.identity(old[profile])),"_SPEC = "+JSON.stringify(U.identity(files[profile])),"complete current profile identity");
edit(tensor,'    _need(path.read_bytes() == raw, "complete public journal readback")\n','    _need(path.read_bytes() == raw, "complete public journal readback")\n    return _identity(raw)\n',"return identity of complete atomic checkpoint already read back");
edit(tensor,"        self._handles, self._pending, self._events = {}, [], []\n","        self._handles, self._pending = {}, []\n        self._eventlog, self._eventlog_reader, self._admission_identity = None, None, None\n","constant event-writer state replaces resident duplicate history");
edit(tensor,'            self._save("FAIL_INITIALIZATION")\n            raise','            self._save_failure("FAIL_INITIALIZATION", error)\n            self._close_eventlog_after_failure(error)\n            raise',"preserve initialization failure when journal cleanup also fails");
const dtypeLine='        self._dtypes = _values.load_dtype(dtype_runtime, receipts=self._journal / "dtype")\n';
edit(tensor,dtypeLine,'        journal_path, journal_raw = modules["journal"]\n        journal_module = _module(journal_path, journal_raw, "heptatorch_append_request_journal")\n        self._eventlog_reader = journal_module.read_event_log\n        self._eventlog = journal_module.EventJournal(self._journal / "request-events.jsonl")\n'+dtypeLine,"open exact admitted request journal before native dtype or Session creation");
const oldSave=method(files[tensor],"_save");
need(oldSave.startsWith("    def _save(self, status):\n")&&oldSave.includes("complete_request_events=self._events,"),"entire original final runtime dump");
const originalDump=oldSave.slice("    def _save(self, status):\n".length).replace("complete_request_events=self._events,","complete_request_events=events,");
edit(tensor,oldSave,input.complete_save_prefix+originalDump,"small live states and immutable admission; complete original terminal fields retained");
edit(tensor,method(files[tensor],"_exchange_locked"),input.complete_exchange,"complete durable started/terminal records before native request and return");
edit(tensor,'                self._save("FAIL_NATIVE_CLOSURE")\n                raise','                self._save_failure("FAIL_NATIVE_CLOSURE", error)\n                self._close_eventlog_after_failure(error)\n                raise',"retain original closure failure and close journal on failure");
edit(tensor,"                    self._handles.clear()\n                    self._pending.clear()\n","                    self._handles.clear()\n                    self._pending.clear()\n                    if self._eventlog is not None:\n                        self._eventlog.close()\n","finish journal descriptor cleanup with original public-handle cleanup");
need(Array.isArray(input.complete_cleanup_edits)&&input.complete_cleanup_edits.length===3,"three complete inherited cleanup protections");
for(const row of input.complete_cleanup_edits)edit(tensor,row.before,row.after,row.label);
need(!files[tensor].includes("self._events"),"no resident duplicate full request-history array");
need(!Object.hasOwn(files,modulePath),"new complete journal file");
files[modulePath]=input.complete_journal_source;added.push({path:modulePath,...journalPin});
const install=root+"/install.py";
edit(install,'c.need(len(installed) == 6 and not set(installed) & set(before),\n           "six explicit new files; no original package replacement")','c.need(len(installed) == 7 and not set(installed) & set(before),\n           "seven explicit new files; no original package replacement")',"exact seventh installed journal file and original four dtype files retained");
const checker=test+"/check.py";
edit(checker,'and spec["Owner"] == contract["Owner"] and len(spec["helper_sources"]) == 4,\n           "one fixed runtime catalogue with unchanged original wire helpers")','and spec["Owner"] == contract["Owner"] and len(spec["helper_sources"]) == 5\n           and set(spec["helper_sources"]) == {"current", "catalog", "client", "protocol", "journal"}\n           and spec["helper_sources"]["journal"]["identity"] == contract["request_journal"]["source"],\n           "four original helpers and one complete source-bound journal")',"all five exact source-bound helpers");
const reader=test+"/readback.py";
edit(reader,"import argparse\n","import argparse\nimport hashlib\n","independent streaming prefix hash");
edit(reader,"def read_session(row, c, contract, build_proof):\n",input.complete_independent_reader+"def read_session(row, c, contract, build_proof):\n","independent complete append-log and final-runtime join");
edit(reader,'    runtime = c.decode(runtime_raw)\n','    runtime = c.decode(runtime_raw)\n    journal_proof, journal_files = read_request_journal(root, runtime, c)\n',"join every complete original request event before unchanged native predicates");
edit(reader,"facts = [runtime_file, transport_file, request_file, response_file, lifetime_file, object_file, argument_file]","facts = [runtime_file, transport_file, request_file, response_file, lifetime_file, object_file, argument_file] + journal_files","retain all original receipt files and all four new complete journal files");
edit(reader,'        complete_input_files=facts, native_exit_code=0, public_handles_remaining=0,','        complete_input_files=facts, complete_request_journal=journal_proof,\n        native_exit_code=0, public_handles_remaining=0,',"record complete independent request-journal result without changing original frame results");
const readme=root+"/README.md";
edit(readme,"The source installer adds six files","The source installer adds seven files","installed complete source population");
edit(readme,"## Public protocol\n",input.complete_journal_documentation+"\n## Public protocol\n","document live-state and terminal-report timing");
const updated=clone(contract);
for(const p of Object.keys(updated.production_files))updated.production_files[p]=U.identity(files[p]);
updated.production_files[modulePath]=journalPin;
for(const name of Object.keys(updated.installed_package))updated.installed_package[name]=U.identity(files[root+"/package/"+name]);
updated.installed_package["heptatorch/_tensor_journal.py"]=journalPin;
updated.request_journal={component_publication:input.journal_publication,component_source:input.journal_origin,source:journalPin,source_only_integration:true,inherited_cleanup_calls_protected:3,complete_original_exception_preserved_when_cleanup_raises:true,cleanup_source_peer:input.cleanup_source_peer,actual_component_workflow:50499990942,actual_component_outcome:"PENDING_RECEIPT",actual_integration_workflow_outcome:"PENDING",complete_original_final_runtime_fields_preserved:true,complete_original_session_bytes_unchanged:true,steady_state_request_history_list_retained:false,original_Session_rows_storage_unchanged:true,original_fifty_two_workflow_steps_retained:true};
whole(contractPath,pretty(updated),"bind every changed complete source, installed journal and original dtype ancestry");
const line=old[wfPath].split("\n").filter(x=>x.startsWith("          pins = {")&&x.includes('"'+tensor+'"'));
need(line.length===1,"one complete Tensor workflow source dictionary");
const currentPins=JSON.parse(line[0].slice("          pins = ".length)),newPins=clone(currentPins);
need(Object.keys(currentPins).length===16,"all sixteen old source/contract pins");
for(const p of Object.keys(currentPins)){need(files[p]!==undefined,"complete workflow input "+p);newPins[p]=U.identity(files[p]);}
newPins[modulePath]=journalPin;
edit(wfPath,line[0],"          pins = "+JSON.stringify(newPins),"all seventeen complete current Tensor workflow pins");
const steps=raw=>[...raw.matchAll(/^      -(?: name: (.+)|\n        name: (.+))$/gm)].map((m,i,a)=>{const name=m[1]||m[2];return {name:name.startsWith('"')?JSON.parse(name):name,raw:raw.slice(m.index,i+1<a.length?a[i+1].index:raw.length)};});
const beforeSteps=steps(old[wfPath]),afterSteps=steps(files[wfPath]);
need(beforeSteps.length===52&&afterSteps.length===52,"all original fifty-two steps");
const changed=beforeSteps.map((x,i)=>x.raw!==afterSteps[i].raw?i+1:null).filter(x=>x!==null);
need(changed.length===1&&beforeSteps[changed[0]-1].name==="Bind every Tensor source and current four-argument Owner interface","only source-pin step changes");
for(let i=0;i<52;i++)need(beforeSteps[i].name===afterSteps[i].name,"complete original workflow order");
const unchangedMethods=["_check_open","_recheck","_release_locked","_drain_locked","_require_tensor","_adopt_locked","tensor","_metadata_locked","_metadata","_read_values","_tolist","_add","_close_tensor","collect","_terminate_after_failure"];
for(const name of unchangedMethods)need(method(old[tensor],name)===method(files[tensor],name),"unchanged complete Runtime numerical/Owner method "+name);
const tensorClass=raw=>raw.slice(raw.indexOf("class Tensor:"),raw.indexOf("class Runtime:"));
need(tensorClass(old[tensor])===tensorClass(files[tensor]),"entire original public Tensor class unchanged");
for(const name of ["current","catalog","client","protocol"])need(JSON.stringify(spec.helper_sources[name])===JSON.stringify(newSpec.helper_sources[name]),"complete original helper "+name);
for(const key of Object.keys(contract))if(!["production_files","installed_package"].includes(key))need(JSON.stringify(contract[key])===JSON.stringify(updated[key]),"unchanged original contract "+key);
const inverse={...files};
for(let i=edits.length-1;i>=0;i--){const e=edits[i],raw=inverse[e.path];need(JSON.stringify(U.identity(raw))===JSON.stringify(e.output)&&raw.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"whole inverse current input "+i);inverse[e.path]=raw.slice(0,e.character_offset)+e.before+raw.slice(e.character_offset+e.after.length);need(JSON.stringify(U.identity(inverse[e.path]))===JSON.stringify(e.input),"whole inverse current output "+i);}
for(const row of added)delete inverse[row.path];
need(Object.keys(inverse).length===17&&Object.keys(old).every(p=>inverse[p]===old[p]),"recover every complete parent file");
return {schema:"heptatorch.public.tensor-journal.integration-derivation.v2",status:"PASS_COMPLETE_SOURCE_DERIVATION_ONLY",complete_files:files,complete_edits:edits,complete_additions:added,all_seventeen_parent_files_recovered:true,unchanged_original_Runtime_methods:unchangedMethods,entire_original_Tensor_class_unchanged:true,original_workflow_steps:52,changed_workflow_step_ordinals:changed,complete_production_count:Object.keys(updated.production_files).length,complete_installed_count:Object.keys(updated.installed_package).length,Python_executed:false,native_executed:false,numerical_qualification:false};
}