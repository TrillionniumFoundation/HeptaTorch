function wide3870NativePeerPins(S) {
const {input,U,f,C,O,g,need,eq,pin,has}=S;
for(const name of Object.keys(f).sort())pin(f[name],input.complete_file_origins[name],"whole current file "+name);
need(Object.keys(f).length===17,"all17 current files");
for(const [key,field]of [["generator_input","complete_original_generator_input"],["original_supervisor","complete_original_supervisor"],["original_cold","complete_original_cold"],["original_image16_wrapper","complete_original_image16_wrapper"],["original_input32_builder","complete_original_input32_builder"],["source_preparer","complete_source_preparer"],["original_preflight","complete_original_preflight"],["source_partition","complete_source_partition"],["source_builder","complete_source_builder"],["source_manifest","complete_source_manifest"]])pin(input[field],input.origins[key],"whole dependency "+key);
for(const key of ["baseline_commit","upstream_commit","compiler","linker","limits","source_partition_limits","native_tool_timeout_seconds","outer_phase_timeout_seconds","original_toolchain_phase_timeout_seconds","job_timeout_minutes","Owner_source","RNG_source","base_inputs","qualified_streamed_linker","recorded_builder","original_Owner_source","current_producer_workspace","current_fresh_linker_builds","current_fresh_linker_native_children","historical_finite_linker_gate_reexecuted_this_run","actual_native_identity"])eq(C[key],O[key],"original entire native constraint "+key);
eq(C.candidate,{bytes:12638503,sha256:"a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"},"exact3870 source");
eq([C.functions,C.units,C.total_native_defined_functions,C.global_exports,C.import_declarations,C.Owner_imports],[3870,63,3898,3881,5842,21],"actual declared source ABI census");
eq(C.Owner_source,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"},"whole21-import Owner");
eq(C.source_packing_limits,{functions:65,instructions:3600,blocks:1000},"separate original packing constraints");
eq([C.cold_builds,C.expected_application_compiler_linker_children,C.current_fresh_linker_builds,C.current_fresh_linker_native_children],[2,128,2,8],"separate two runtime cold builds and two fresh linkers");
need(2*(C.units+1)===128&&4+2*C.units===130,"128 runtime children/130 compared products derived from63 units");
need(C.native_execution_enabled===false&&C.source_preflight_actual_receipt===null&&C.source_preflight_qualification_required===true,"disabled current execution pending actual source receipt");
for(const key of ["current_runtime_image","current_runtime_ELF","current_runtime_stack"])need(C[key]===null,"no current identity invented "+key);
for(const key of ["compiler_executed","linker_executed","application_executed","Torch_executed","runtime_qualified"])need(C[key]===false,"draft actual flag remains false "+key);
eq(C.source_same_process_original_calls,["prepare.main","partition.main","build.main(--check-only)"],"same-process original source API");
need(C.source_supervised_processes===1&&C.original_Adam16_gate_unchanged===true&&C.wide_application_entry_pending===true,"source supervisor separated from application");
for(const[k,e]of [["public48",[48,384,9312,"HTOPT066"]],["public8",[8,64,1552,"HTOPT065"]]]){const x=C.wide_fixtures[k];eq([x.cases,x.cycles,x.snapshots,x.protocol],e,"original "+k+" fixture census");eq([x.native_public_fields,x.reference_archived_fields],[12,14],"original public/archive fields "+k);}
need(C.wide_fixtures.actual_results===null&&C.wide_fixtures.four_prior_pow_differences_preserved===true,"prior numerical failures and current pending results");
const manifest=JSON.parse(input.complete_source_manifest);eq(manifest,g.spec.preflight_manifest,"entire source-preflight manifest");need(Object.keys(manifest.inputs).length===107&&g.spec.source_roster.length===102,"complete107/102 source populations");
for(const[path,p]of Object.entries(manifest.inputs))eq(C.repository_inputs[path],p,"source-preflight pin "+path);
for(const row of g.spec.source_roster)eq(C.repository_inputs[row.path],{bytes:row.bytes,sha256:row.sha256},"source-package pin "+row.path);
}

function wide3870NativePeerSource(S) {
const{input,U,f,C,g,old,need,eq,pin,has,def}=S;
const d=JSON.parse(f["source-preflight-context-edits.json"]);
need(d.complete_original===input.complete_original_preflight&&d.complete_current===f["source_preflight.py"],"whole original/current verifier bound");
eq(d.edits,[{before:'return {key: os.environ[key] for key in names}',after:'return {key: os.environ[key] for key in names if key in os.environ}'},{before:'source_publication=os.environ["GITHUB_SHA"]',after:'source_publication=os.environ.get("GITHUB_SHA")'}],"exact two missing-context expressions");
let raw=d.complete_original;for(const e of d.edits){need(raw.split(e.before).length===2,"unique context forward");raw=raw.replace(e.before,e.after);}need(raw===d.complete_current,"whole18070 verifier forward");
for(const e of [...d.edits].reverse()){need(raw.split(e.after).length===2,"unique context inverse");raw=raw.replace(e.after,e.before);}need(raw===d.complete_original,"whole18045 verifier inverse");
pin(input.complete_original_supervisor,d.original_supervisor,"actual original supervisor pin");
const defs=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)].map(x=>x[1]),unchanged=[];
for(const name of defs)if(!["context","after"].includes(name)){need(def(raw,name)===def(d.complete_current,name),"complete unchanged original verifier "+name);unchanged.push(name);}
need(unchanged.length===11,"eleven entire original verifier functions unchanged");
has(input.complete_original_supervisor,"env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'}","real supervisor intentionally omits GitHub");
for(const x of ["receipt[name + '_EOF'] = True","receipt['forced_cleanup'] = True","running_descendants_after_cleanup=sorted(remaining)","'exact-PID-starttime-and-pidfd-signals'"])has(input.complete_original_supervisor,x,"full unchanged supervision "+x);
for(const x of ["verifier.before(common.ROOT, output, manifest)","status = preparer.main()\n    finally:\n        sys.argv = original_argv","verifier.after(common.ROOT, output, manifest)","status == 0 and sys.argv is original_argv",'str(output / "prepared")','preparer.COMPOSER == contract["repository_inputs"][contract["source_composer_path"]]','verifier.MANIFEST_PIN == contract["repository_inputs"][manifest_path]','verifier.SOURCE_NS == contract["source_namespace"]'])has(f["compose.py"],x,"real source API "+x);
need(!f["compose.py"].includes("verifier.main("),"no call or bypass rewriting of original environment-sensitive main");
for(const x of ['parser.add_argument("--producer-root", type=Path, required=True)','parser.add_argument("--output", type=Path, required=True)','part.main()\n        finally:\n            sys.argv = original_argv','status = part.build.main(build_argv)','"--check-only"','"native_children":0','"same_process":True'])has(input.complete_source_preparer,x,"actual preparer CLI/return "+x);
for(const x of ["3870","63","3898","3881","5842","43366","39504",'["original_global_prediction_accepted"] is False','["actual_ELF_relocation_rows_received"] is False'])has(f["source.py"],x,"source facts/pending native "+x);
const oh=U.identity(old["common.py"]).sha256,nh=U.identity(f["common.py"]).sha256;
S.bound=r=>r.split(oh).join(nh);
S.numeric=r=>{for(const[a,b]of [["3777","3870"],["3805","3898"],["3788","3881"],["5513","5842"],["42250","43366"],["38026","39504"]])r=r.replace(new RegExp("\\b"+a+"\\b","g"),b);return r.split("main3777").join("main3870").split("MAIN3777").join("MAIN3870");};
for(const name of ["cold.py","run.py","stage.py","custody.py"])need(S.bound(S.numeric(old[name]))===f[name],"entire original controller retained through target/count/common-pin changes "+name);
for(const name of ["linker.py","native_build.py"])need(S.bound(old[name])===f[name],"entire old "+name+" only common pin changes");
for(const name of ["qualified-linker.json","native-build-edits.json"])need(old[name]===f[name],"complete unchanged "+name);
for(const name of Object.keys(f).filter(n=>n.endsWith(".py")&&!["common.py","source_preflight.py"].includes(n))){has(f[name],nh,"whole common import pin "+name);has(f[name],"if _common_path.read_bytes() != _common_raw:","whole common source reread "+name);}
S.context={original:U.identity(d.complete_original),current:U.identity(d.complete_current),edits:d.edits,whole_forward_inverse:true,unchanged_functions:unchanged,supervisor:d.original_supervisor};
}

function wide3870NativePeerBuild(S) {
const {input,U,f,C,O,g,old,need,eq,pin,has,def}=S;
const edits=[
['LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"','LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"'],
['"objects": 64, "link_bytes": 33554432, "stack_path_bytes": 8384512,','"objects": 64, "link_bytes": 33554432, "image_bytes": 16777216, "stack_path_bytes": 8384512,'],
['len(image) <= LIMITS["link_bytes"]','len(image) <= LIMITS["image_bytes"]'],
['        bind(Path(__file__).resolve())\n','        bind(Path(__file__).resolve())\n        bind(_IMAGE16_WRAPPER, _IMAGE16_WRAPPER_SHA)\n        bind(_IMAGE16_LOCK, _IMAGE16_LOCK_SHA)\n'],
['              "units": [], "processes": []}\n','              "units": [], "processes": []}\n    report["linker_image16_derivation"] = _IMAGE16_DERIVATION\n']
];
const ledger=JSON.parse(f["native-build-edits.json"]);
let image16=input.complete_original_input32_builder;
for(const [before,after]of edits){need(image16.split(before).length===2,"unique original image16 edit");image16=image16.replace(before,after);}
pin(image16,ledger.original,"whole original image16 builder");
let back=image16;for(const[before,after]of [...edits].reverse()){need(back.split(after).length===2,"unique original image16 inverse");back=back.replace(after,before);}need(back===input.complete_original_input32_builder,"whole original input32 restored");
let current=image16;
need(ledger.edits.length===8,"eight explicit recording/Owner/qualified-linker edits");
for(const e of ledger.edits){pin(current,e.before_source,"recorded builder before "+e.ordinal);need(current.slice(e.at,e.at+e.before.length)===e.before,"exact recorded builder coordinate "+e.ordinal);need(current.split(e.before).length===2,"unique builder context "+e.ordinal);current=current.slice(0,e.at)+e.after+current.slice(e.at+e.before.length);pin(current,e.after_source,"recorded builder after "+e.ordinal);}
pin(current,ledger.current,"whole19784 recorded builder");eq(ledger.current,C.recorded_builder,"fixed actual recorded builder contract");
let inverse=current;for(const e of [...ledger.edits].reverse()){need(inverse.slice(e.at,e.at+e.after.length)===e.after,"whole coordinate inverse "+e.ordinal);inverse=inverse.slice(0,e.at)+e.before+inverse.slice(e.at+e.after.length);}need(inverse===image16,"recorded builder whole inverse");
for(const name of ["require","sha","digest","unique_object","json_bytes","relative","read_file","signature","parse_source","check_sources"])need(def(current,name)===def(input.complete_original_input32_builder,name),"entire original builder function unchanged "+name);
eq(ledger.candidate_Owner_source,C.Owner_source,"explicit26483 Owner");
eq(ledger.original_Owner_source,C.original_Owner_source,"explicit19708 Owner parent");
eq(ledger.qualified_native,C.linker,"actual historical streamed-linker identity");
need(ledger.Owner_support_unchanged===false&&ledger.exact_Owner_support_identity_rebound===true,"Owner replacement declared rather than inherited");
for(const x of [
'old, _ = SOURCE_MODULE.originals(inputs, base, contract)',
'check_receipt, check_partition, check_native = old.check_receipt, SOURCE_MODULE.check_partition, old.check_native',
'proof, source_binding = SOURCE_MODULE.bind(admission, ROOT, contract)',
'LINKER_MODULE.rebind(output.parent, base, upstream, contract)',
'LINKER_MODULE.rebind(root, ROOT, UPSTREAM, contract) == tool_binding',
'SOURCE_MODULE.bind(admission, ROOT, contract) == (proof, source_binding)',
'read(admission / "result.json") == (admitted_raw, admitted_fact)',
'check_partition(source, contract, proof, candidate) == partitions[side]',
'expected_application_compiler_linker_children"] == 128',
'fresh_candidate_native_children"] == 8',
'len(report["processes"]) == 64',
'row["environment"] == {"PATH": ""} and row["timeout_seconds"] == 120',
'!= (fb["stat"]["st_dev"], fb["stat"]["st_ino"])',
'a == b and (fa["stat"]["st_dev"], fa["stat"]["st_ino"])'
])has(f["cold.py"],x,"complete same-workspace cold predicate "+x);
for(const x of ['names = ["heptatorch", "runtime.hepta", "manifest.json", "link.request.bin"]','for suffix in (".hepta", ".o")','actual_ELF_relocation_rows_independently_counted_here=False','Torch_executed=False, runtime_qualified=False'])has(f["cold.py"],x,"full compared products/qualification boundary "+x);
for(const x of ['need(len(forwarded) == 10 and forwarded[::2] ==','["--manifest", "--source-root", "--compiler", "--linker", "--output"]','implementation.main(forwarded)','inputs.finish()','finally:','complete-original-image16-builder.py','complete-recorded-image16-builder.py','complete-native-argument-derivation.json','implementation.LIMITS == contract["limits"]','implementation.SUPPORT["owners"] == contract["Owner_source"]["sha256"]'])has(f["native_build.py"],x,"actual native builder interface "+x);
const phases=["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold"];
has(f["run.py"],'NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")',"exact seven phases");
for(const x of ['for required in NORMAL[:NORMAL.index(phase)]','prior["complete_producer_report"]','old.check_receipt(prior["process_receipt"], root / "processes" / required)','registry["context"] == workflow_context()','never overwrite an attempted phase or reuse its receipts','receipt = supervisor.execute(argv, directory, timeout, cwd=base)','row.update(status="FAIL"','registry["earlier_failure_conclusions_changed"] = False'])has(f["run.py"],x,"sequential process/failed-attempt preservation "+x);
const wf=f["hia-main3870-wide-adam-native.yml"];
need(/^    if: false$/m.test(wf)&&!/^    env:/m.test(wf),"inactive job and no invalid job env");
has(wf,'permissions:\n  contents: "read"',"readonly workflow");
const starts=[...wf.matchAll(/^      -$/gm)].map(x=>x.index);
need(starts.length===15,"fifteen complete native-only workflow steps");
const steps=starts.map((at,n)=>wf.slice(at,n+1<starts.length?starts[n+1]:wf.length));
need(steps.slice(0,3).every(x=>x.includes('uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"')),"three fixed checkouts");
has(steps[1],'ref: "'+C.baseline_commit+'"',"fixed complete original baseline checkout");
has(steps[2],'ref: "'+C.upstream_commit+'"',"fixed upstream checkout");
for(let n=0;n<phases.length;n++){const phase=phases[n];has(steps[n+3],C.namespace+'/run.py --phase '+phase+' --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --root "$RUNNER_TEMP/hia-main3870-wide-adam"',"exact same-workspace phase "+phase);}
for(let n=10;n<15;n++)need(steps[n].includes('if: "always()'),"always failure evidence step "+(n+1));
has(steps[10],'--phase custody',"attempted-input custody");
has(steps[11],'--contract-sha256 '+U.identity(f["contract.json"]).sha256,"whole archive contract pin");
has(steps[13],"steps.upload.outcome == 'failure'","only failed-upload retry");
has(steps[14],'"earlier_failure_conclusions_changed":False',"final artifact does not change failure");
need(!steps[14].split("\n").some(x=>/^    env:/.test(x))&&steps[14].includes("        env:\n"),"final artifact env is step-scoped");
const left=wf.indexOf("          pins = "),end=wf.indexOf("\n          for name, pin in pins.items():",left);
need(left>=0&&end>left,"complete workflow fixed-pins object");
const pins=JSON.parse(wf.slice(left+"          pins = ".length,end).split("\n").map((x,n)=>n?x.slice(10):x).join("\n"));
const expected={...C.repository_inputs};
for(const[name,p]of Object.entries(C.local_inputs))expected[C.namespace+"/"+name]=p;
expected[C.namespace+"/contract.json"]=U.identity(f["contract.json"]);
need(Object.keys(pins).length===165&&Object.keys(expected).length===165,"complete165 workflow source bindings");
for(const path of Object.keys(expected).sort())eq(pins[path],expected[path],"whole workflow pin "+path);
eq(Object.keys(pins).sort(),Object.keys(expected).sort(),"no missing/additional workflow pins");
const sparse=steps[0].split("          sparse-checkout: |\n")[1].trimEnd().split("\n").map(x=>x.trim());
for(const path of Object.keys(pins))need(sparse.some(p=>path===p||path.startsWith(p+"/")),"actual sparse checkout includes "+path);
for(const x of ["import json","RAW_PART = 900000","MAX_STREAM = 1 << 20","MAX_ENCODED = 4 << 20","MAX_FILE = 16 << 20","MAX_SELECTED = 64 << 20",'json.dumps(plan, indent=2, sort_keys=True, allow_nan=False)','total_encoded <= MAX_ENCODED','complete contiguous whole report recovery','whole_selected_bytes=total_raw'])has(f["archive.py"],x,"unchanged complete-report export/budget "+x);
need(!wf.includes("run_native.py")&&!wf.includes("torch_case.py"),"native-only workflow does not run pending wide applications");
S.build={original_input32:U.identity(input.complete_original_input32_builder),original_image16:U.identity(image16),recorded_builder:U.identity(current),five_original_image16_edits:edits,recorded_edits:ledger.edits,full_forward_inverse:true,original_check_sources_unchanged:true};
S.workflow={complete_identity:U.identity(wf),steps:15,pins:Object.keys(pins).length,complete_pins:pins,job_disabled:true,normal_phases:phases,cold_runtime_children:128,separate_fresh_linker_children:8,whole_compared_files:130,actual_new_image_received:false};
}

function reviewWide3870NativeFiniteInterfaces(input,U) {
const checks=[];
function need(ok,label){checks.push({label,pass:ok===true});if(ok!==true)throw new Error("finite3870 peer: "+label);}
function stable(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(stable).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";}
function eq(a,b,label){need(stable(a)===stable(b),label);}
function pin(raw,p,label){need(typeof raw==="string"&&p&&Number.isSafeInteger(p.bytes)&&typeof p.sha256==="string",label+" input");eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256},label+" bytes/SHA");}
function has(raw,needle,label){need(typeof raw==="string"&&raw.includes(needle),label);}
function def(raw,name){const m=new RegExp("^def "+name+"\\(","m").exec(raw);if(!m)throw Error("missing full Python def "+name);const tail=raw.slice(m.index);const end=/\n(?=def |if __name__ ==)/.exec(tail);return(end?tail.slice(0,end.index+1):tail).trimEnd()+"\n";}
const f=input.complete_files,g=JSON.parse(input.complete_original_generator_input),old=g.parent_files,C=JSON.parse(f["contract.json"]),O=JSON.parse(old["contract.json"]);
const S={input,U,f,C,O,g,old,need,eq,pin,has,def};
wide3870NativePeerPins(S);wide3870NativePeerSource(S);wide3870NativePeerBuild(S);
return{schema:"heptatorch.main3870.inactive-native-finite-interface-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACE_REVIEW",checks:checks.length,complete_checks:checks,complete_current_files:Object.keys(f).sort().map(name=>({name,origin:input.complete_file_origins[name],identity:U.identity(f[name])})),complete_input_origins:input.origins,context_derivation:S.context,original_builder_derivation:S.build,workflow:S.workflow,scope:{current_source:C.candidate,functions:C.functions,Owner:C.Owner_source,original_compiler_linker_limits:C.limits,source_packing_limits:C.source_packing_limits,complete_parent_acceptance_functions_preserved:true,source_preflight_receipt_pending:true,original_Adam16_failure_not_changed:true,no_python_syntax_execution_or_import_performed:true,no_whole_HIA_or_partition_replay:true,no_native_Torch_or_VM_execution:true,no_actual_image_or_ELF_claim:true,qualification:"INACTIVE_PENDING_REAL_SOURCE_RECEIPT_AND_FRESH_NATIVE_GATE"}};
}