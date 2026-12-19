function reviewWide3870ApplicationInterfaces(input,U){
"use strict";
const checks=[],clauses=[],derivations=[],function_bindings=[],workflow_bindings=[];
function need(ok,label,observed){checks.push({ordinal:checks.length+1,label,pass:!!ok,...(observed===undefined?{}:{observed})});if(!ok){const e=new Error("SOURCE interface assertion: "+label);e.partial={checks,clauses,derivations,function_bindings,workflow_bindings};throw e;}}
function stable(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(stable).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+stable(v[k])).join(",")+"}";}
function eq(a,b,label){need(stable(a)===stable(b),label);}
function pin(raw,want,label){const got=U.identity(raw);eq(got,{bytes:want.bytes,sha256:want.sha256},label);return got;}
function has(raw,parts,label){for(let i=0;i<parts.length;i++){const text=parts[i],offset=raw.indexOf(text);need(offset>=0,label+" clause "+i);clauses.push({label,ordinal:i,offset,text,identity:U.identity(text)});}}
function sequence(raw,parts,label){let at=-1;for(let i=0;i<parts.length;i++){const next=raw.indexOf(parts[i],at+1);need(next>=0,label+" ordered clause "+i,{offset:next});at=next;}}
function count(s,p){return s.split(p).length-1;}
function coords(raw,offsets,before,after,label){let at=0,out="";for(const offset of offsets){need(Number.isSafeInteger(offset)&&offset>=at&&raw.slice(offset,offset+before.length)===before,label+" exact coordinate",{offset});out+=raw.slice(at,offset)+after;at=offset+before.length;}return out+raw.slice(at);}
function inverse(original,edits,expected,label){let raw=original;for(let i=0;i<edits.length;i++){const e=edits[i];pin(raw,e.before_source,label+" stage "+i+" before");need(count(raw,e.before)===e.count&&e.count===e.before_offsets.length,label+" stage "+i+" complete occurrences");const next=coords(raw,e.before_offsets,e.before,e.after,label+" forward "+i);need(next===raw.split(e.before).join(e.after),label+" global forward "+i);pin(next,e.after_source,label+" after "+i);need(coords(next,e.after_offsets,e.after,e.before,label+" reverse "+i)===raw,label+" coordinate inverse "+i);need(next.split(e.after).join(e.before)===raw,label+" global inverse "+i);raw=next;}need(raw===expected,label+" complete target");for(let i=edits.length-1;i>=0;i--)raw=coords(raw,edits[i].after_offsets,edits[i].after,edits[i].before,label+" entire inverse "+i);need(raw===original,label+" complete original restored");derivations.push({label,original:U.identity(original),current:U.identity(expected),edits:edits.length,forward:true,coordinate_inverse:true,global_inverse:true});}
function definitions(raw){const lines=raw.match(/[^\n]*(?:\n|$)/g).filter(Boolean),out={};for(let i=0;i<lines.length;i++){const m=/^(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)[(:]/.exec(lines[i]);if(!m)continue;let j=i+1;while(j<lines.length&&(/^[ \t\r\n]/.test(lines[j])||lines[j].startsWith("#")))j++;need(!Object.prototype.hasOwnProperty.call(out,m[1]),"unique top-level Python definition "+m[1]);out[m[1]]=lines.slice(i,j).join("");i=j-1;}return out;}
function steps(raw){const marks=[...raw.matchAll(/^      -\s*$/gm)].map(m=>m.index);return{prefix:raw.slice(0,marks[0]),steps:marks.map((p,i)=>raw.slice(p,i+1<marks.length?marks[i+1]:raw.length))};}
const ns="tests/main3870_wide_adam_public48_8_v1",nativeNS="tools/current_runtime/main3870_wide_adam_native_v1",wfPath=".github/workflows/hia-main3870-wide-adam-native.yml";
need(input.schema==="heptatorch.wide3870.application-independent-interface-peer.input.v1","exact independent peer input schema");
pin(input.complete_ready,input.subject.ready,"entire fixed author ready");
const ready=JSON.parse(input.complete_ready),F=input.complete_files,c=JSON.parse(F["contract.json"]),P=JSON.parse(F["source-provenance.json"]);
pin(input.complete_workflow_input,input.complete_workflow_input_origin,"entire immutable workflow input");
pin(input.complete_workflow_derivation,input.complete_workflow_derivation_origin,"entire immutable workflow derivation");
const wi=JSON.parse(input.complete_workflow_input),wd=JSON.parse(input.complete_workflow_derivation),N=wi.native_files,n=JSON.parse(N["contract.json"]);
eq(input.complete_file_origins,ready.production_files,"all37 source origins exactly final ready");
need(Object.keys(F).length===37&&ready.production_files.length===37,"exact36 application plus one workflow population");
const currentRoster={};
for(const row of ready.production_files){const key=row.path.startsWith(ns+"/")?row.path.slice(ns.length+1):row.path;need(Object.prototype.hasOwnProperty.call(F,key),"complete actual file present "+key);currentRoster[row.path]=pin(F[key],row,"full actual source "+key);}
need(Object.keys(c.local_inputs).length===35,"exact35 application inputs plus contract");
eq(Object.keys(c.local_inputs).sort(),Object.keys(F).filter(x=>x!==wfPath&&x!=="contract.json").sort(),"no missing or undeclared application source");
for(const name of Object.keys(c.local_inputs).sort())pin(F[name],c.local_inputs[name],"contract full local input "+name);
const source={bytes:12638503,sha256:"a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"},owner={bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"};
eq(c.source,source,"new3870 whole runtime source");eq(c.Owner_source,owner,"new21-import whole Owner");
eq(c.source,n.candidate,"application native candidate source");eq(c.Owner_source,n.Owner_source,"application actual native Owner");
eq(c.native_producer.namespace,nativeNS,"exact native namespace");eq(c.native_producer.source_publication,input.subject.source_publication,"fixed published source");eq(c.native_producer.draft_publication,input.subject.native_publication,"fixed inactive native parent");
pin(N["contract.json"],c.native_producer.contract,"full native contract bound by application");eq(c.source_contract,c.native_producer.contract,"second exact producer contract pin");
need(Object.keys(N).length===16,"unchanged sixteen native files retained by workflow input");
for(const name of Object.keys(N).sort())pin(N[name],input.complete_native_origins[name],"fixed prior native file "+name);
pin(wi.parent_workflow,input.complete_native_origins["hia-main3870-wide-adam-native.yml"],"whole original15-step native workflow");
for(const key of ["execution_enabled","application_executed","compiler_executed","linker_executed","Torch_executed","runtime_qualified","original14_qualified","original35_qualified","whole_PyTorch_rewrite_complete","old_Adam16_result_inherited","current_native_qualification_transferred","old_c55d_or8492_image_reused","original_reference_received"])need(c[key]===false,"application remains false: "+key);
for(const key of ["source_preflight_actual_receipt","current_runtime_image","current_runtime_ELF","current_runtime_stack"])need(c[key]===null&&n[key]===null,"both actual pending fields remain null: "+key);
need(n.native_execution_enabled===false&&n.functions===3870&&n.units===63&&n.Owner_imports===21,"native disabled complete current census");
need(n.expected_application_compiler_linker_children===128&&n.current_fresh_linker_native_children===8,"build child populations separate");
for(const[a,b]of[["native_original_limits","limits"],["source_partition_limits","source_partition_limits"],["source_packing_limits","source_packing_limits"],["compiler","compiler"],["qualified_streamed_linker","qualified_streamed_linker"],["qualified_recorded_builder","recorded_builder"],["original_global_source_prediction","original_global_source_prediction"]])eq(c[a],n[b],"entire unchanged producer policy "+a);
eq(c.comparison,{f32_tolerance:0,f64_tolerance:0,policy:"exact_complete_finite_words_and_all_public_metadata",signed_zero_exact:true},"original zero tolerance policy");
eq(c.public_fields,["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex"],"all original12 public fields");
need(c.archived_reference_fields.length===14&&c.archived_reference_fields.includes("is_view")&&c.archived_reference_fields.includes("storage_hex"),"all14 historical fields retained separately");
eq(c.original_comparator_negative_controls,["changed_request_magic_rejected","changed_reported_tensor_bytes_rejected","changed_response_ledger_rejected"],"three exact original pure-reader controls");
for(const k of ["Python_executed","native_executed","Torch_executed"])need(P[k]===false&&P.profile_generation[k]===false,"source provenance not execution "+k);
eq(P.profile_generation.source,source,"whole profile generation source");
for(const key of Object.keys(P.profile_generation.files).sort())need(P.profile_generation.files[key]===F[key],"full frozen profile byte equality "+key);
for(const row of P.profile_generation.complete_derivations){pin(row.complete_original,row.original,"complete original derivation "+row.path);pin(row.complete_current,row.current,"complete final derivation "+row.path);inverse(row.complete_original,row.edits,row.complete_current,"profile "+row.path);const names=row.path==="shared/native.py"?["public48/native.py","wide8/native.py"]:[row.path];for(const key of names)need(F[key]===row.complete_current,"exact emitted profile "+key);}
const oldNative=definitions(P.profile_input.native),newNative=definitions(F["public48/native.py"]);
eq(Object.keys(oldNative),Object.keys(newNative),"unchanged complete native observer definition population");
for(const key of Object.keys(oldNative)){need(oldNative[key]===newNative[key],"original observer full body "+key);function_bindings.push({module:"native.py",name:key,identity:U.identity(oldNative[key]),unchanged:true});}
need(F["public48/native.py"]===F["wide8/native.py"],"same exact observed functions for both profiles");
need(F["wide8/public_wire.py"]===P.profile_input.wire&&F["wide8/reader.py"]===P.profile_input.reader&&F["wide8/compare_component.py"]===P.profile_input.compare,"whole original wide8 wire reader comparator preserved");
need(F["public48/public_wire.py"]===P.profile_input.wire.replace("HTOPT065","HTOPT066")&&count(P.profile_input.wire,"HTOPT065")===1,"public48 sole wire protocol change");
need(F["public48/reader.py"]===P.profile_input.reader.replace("HTOPT065","HTOPT066")&&count(P.profile_input.reader,"HTOPT065")===1,"public48 sole saved-frame protocol change");
has(F["public48/native.py"],["NATIVE=None","def observe(binary,out,spec):","need(isinstance(NATIVE,dict)","if __name__=='__main__':raise SystemExit(main())"],"old direct native main remains closed");
const profileCounts={};
for(const name of ["public48","wide8"]){const spec=c.profiles[name],raw=F[name+"/cases.json"],plan=JSON.parse(raw);pin(raw,spec.cases,"full original case JSON "+name);need(raw===P.profile_input.profiles[name].cases,"all original case lexemes remain "+name);eq(plan.comparison,c.comparison,"exact plan comparison "+name);eq(plan.native_tensor_fields,c.public_fields,"public field list "+name);eq(plan.original_tensor_fields,c.archived_reference_fields,"historical field list "+name);
need(plan.expected_case_count===plan.cases.length&&plan.cases.length===spec.case_count,"complete declared case count "+name);
let cycles=0,snapshots=0;for(let i=0;i<plan.cases.length;i++){const row=plan.cases[i];need(Array.isArray(row.cycles)&&row.cycles.length===8,"eight original cycles "+name+"/"+i);need(Number.isSafeInteger(row.expected_snapshot_count)&&row.expected_snapshot_count>0,"complete snapshot count "+name+"/"+i);cycles+=row.cycles.length;snapshots+=row.expected_snapshot_count;}
need(cycles===spec.cycle_count&&cycles===plan.expected_cycle_count&&snapshots===spec.snapshot_count&&snapshots===plan.expected_snapshot_count,"complete original case sums "+name);
const lock=JSON.parse(F[name+"/source-lock.json"]);eq(lock.files.map(x=>x.path).sort(),["cases.json","compare_component.py","native.py","public_wire.py","reader.py"],"all five original-profile lock paths "+name);for(const row of lock.files)pin(F[name+"/"+row.path],row,"full profile lock "+name+"/"+row.path);
profileCounts[name]={cases:spec.case_count,cycles:spec.cycle_count,snapshots:spec.snapshot_count,fields:spec.snapshot_count*12,frames:spec.frame_count};
const cmp=F[name+"/compare_component.py"];
has(cmp,["native['plan']==pin(raw)","for p,want in native['inputs'].items():admit(Path(p),want)","zip(plan['cases'],native['rows'],reference['rows'],strict=True)","nrow['spec']==rrow['spec']==declared","terminal==nrow['transport']","terminal['exit_code']==0 and terminal['stdin_closed_normally'] and terminal['stdout_EOF'] and terminal['stderr_EOF']","C.decode_saved_frames(requests,responses,ledger,terminal['pid'])","C.SavedAdamDefaultReader(frames,nrow,declared).run()","if type(actual[key]) is not type(expected[key]) or actual[key]!=expected[key]:","assert C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)","for p,want in inputs.items():assert pin(Path(p).read_bytes())==want,p","original14_qualified=False","is_view_and_storage_hex_qualification=False"],"complete pure comparison "+name);
for(const control of c.original_comparator_negative_controls)has(cmp,[control],"original control present "+name);
need(cmp.includes(spec.reference.sha256)&&cmp.includes(spec.cases.sha256)&&cmp.includes(spec.native_success_status)&&cmp.includes(spec.reference_status),"full literal reference/case/status pins "+name);
}
const per={};for(const key of ["cases","cycles","snapshots","fields","frames"])per[key]=profileCounts.public48[key]+profileCounts.wide8[key];eq(per,c.expected_populations.per_image,"per-image exact original totals");
const both=Object.fromEntries(Object.entries(per).map(([k,v])=>[k,2*v]));eq(both,c.expected_populations.both_images,"both-image complete expected totals");
eq(both,{cases:112,cycles:896,snapshots:21728,fields:260736,frames:87576},"independent complete finite population");
need(c.expected_populations.independent_native_case_processes===112&&c.expected_populations.runtime_compiler_linker_children===128&&c.expected_populations.separate_fresh_linker_children===8,"case process and build counts not conflated");

const h=c.historical_reference,hm=JSON.parse(F["history/publication-manifest.json"]),ht=JSON.parse(F["history/transport-index.json"]);
need(h.commit==="7a83af5b59c72345a105bb5794c82289bce93e30"&&h.original_files===1630&&h.original_bytes===263679133,"fixed historical full archive scope");
pin(F["history/publication-manifest.json"],h.publication,"whole original publication manifest");
pin(F["history/transport-index.json"],h.transport,"whole original transport index");
eq(hm.archive,h.archive,"historical archive publication identity");eq(ht.archive,h.archive,"historical archive transport identity");eq(hm.archive_index,h.index,"historical archive internal-index identity");eq(ht.index,h.index,"historical transport internal-index identity");
need(Object.keys(hm.files).length===81&&ht.parts.length===76,"original81 published files and76 transport pieces");
const historical={"publication-manifest.json":h.publication};
for(const name of Object.keys(hm.files).sort())historical[name]={bytes:hm.files[name].bytes,sha256:hm.files[name].sha256};
eq(historical,h.complete_fixed_files,"complete82 historical files without current-root substitution");
let offset=0;const names=new Set();for(const row of ht.parts){need(!names.has(row.path)&&row.offset===offset,"historical unique contiguous original piece "+row.path);names.add(row.path);eq(row.encoded,historical[row.path],"whole historical encoded piece pin "+row.path);offset+=row.decoded.bytes;}
need(offset===h.archive.bytes&&h.archive.bytes===14938884,"complete unchanged historical XZ extent");
for(const[name,old]of[["public48","actual_public48"],["wide8","actual_HTOPT065_wide8"]]){const q=hm[old],s=c.profiles[name];eq([q.cases,q.cycles,q.snapshots,q.frames],[s.case_count,s.cycle_count,s.snapshot_count,s.frame_count],"historical exact original census "+name);eq(q.negative_controls,c.original_comparator_negative_controls,"historical pure controls "+name);}
pin(F["archive_reader.py"],P.profile_input_origins.archive_reader,"unchanged original complete-archive reader");
pin(P.profile_input.native,P.profile_input_origins.native,"fixed original observer source identity");
pin(P.profile_input.wire,P.profile_input_origins.wire,"fixed original wire source identity");
pin(P.profile_input.reader,P.profile_input_origins.reader,"fixed original reader source identity");
pin(P.profile_input.compare,P.profile_input_origins.compare,"fixed original comparator source identity");
need(F["basis-resource.py"]===P.complete_original_resource&&F["basis-supervisor.py"]===P.complete_original_supervisor,"both original whole process/resource files preserved");
pin(F["basis-resource.py"],c.basis_resource,"fixed original resource pin");pin(F["basis-supervisor.py"],c.basis_supervisor,"fixed original supervisor pin");
const rw=P.resource_wrapper_derivation;
need(rw.edits.length===1&&rw.after===F["observe_resource.py"],"resource wrapper one explicit main replacement");
for(const e of rw.edits){need(count(rw.before,e.before)===1&&rw.before.indexOf(e.before)===e.offset,"resource original complete main coordinate");need(rw.before.replace(e.before,e.after)===rw.after&&rw.after.replace(e.after,e.before)===rw.before,"resource full source forward/inverse");}
const oldRes=definitions(rw.before),newRes=definitions(rw.after);eq(Object.keys(oldRes),Object.keys(newRes),"resource wrapper original definition set");
eq(Object.keys(oldRes).filter(k=>oldRes[k]!==newRes[k]),["main"],"resource wrapper only main changed");
for(const key of Object.keys(oldRes).filter(x=>x!=="main")){need(oldRes[key]===newRes[key],"resource original helper body "+key);function_bindings.push({module:"observe_resource.py",name:key,identity:U.identity(oldRes[key]),unchanged:true});}
need(rw.before.slice(0,rw.before.indexOf("def main():"))===rw.after.slice(0,rw.after.indexOf("def main():")),"whole resource limits/import/helper prefix preserved");
eq(c.original_resource_limits,{schema:"heptatorch.f32-triple3410.paired-resource.v1",startup_disk_bytes:8589934592,disk_reserve_bytes:2147483648,startup_memory_bytes:3221225472,memory_reserve_bytes:2147483648,group_output_cap_bytes:4294967296,stop_before_group_bytes:3758096384,sample_interval_seconds:2,timeout_seconds:3600},"all original sampled resource limits");
eq([c.effective_resource_child_timeout_seconds,c.outer_phase_timeout_seconds,c.original_wire_request_response_timeout_seconds,c.original_wire_finish_timeout_seconds],[1200,1800,120,15],"effective child/outer/wire/EOF budgets separate");
has(F["common.py"],['SOURCE={"bytes":12638503,"sha256":"a7f0b9c2bb670dd1cf950f880b58a8c6c8d1d1b0df16637b41a1f19a6289635d"}','path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1','state(os.fstat(stream.fileno()))==state(before)','state(path.lstat())==state(before) and len(raw)==before.st_size','duplicate JSON key','non-finite JSON: ','with path.open("xb") as stream:stream.write(raw)','need(read(path)[0]==raw','need(read(path,pin)[0]==raw','def finish(self):','read(path,before["identity"])[1]==before'],"complete current common physical/custody API");
has(F["check_source.py"],['actual_files==set(c["local_inputs"])|{"contract.json"}','compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)','sources[name]==text.encode("utf-8")','functions(sources[name])==functions(old_native)','raw==provenance["profile_input"]["profiles"][name]["cases"].encode()','sources["basis-resource.py"]==provenance["complete_original_resource"].encode()','sources["basis-supervisor.py"]==provenance["complete_original_supervisor"].encode()','historical_archive_received=False,current_runtime_image=None','option_fixture426_executed_on_current_image=False','G.save(out/"report.json",result)'],"complete new source admission interface");
const ref=F["reference.py"];
sequence(ref,['manifest_raw=inputs.read(root/"publication-manifest.json"','for name,pin in manifest["files"].items():inputs.read','receipt=original.restore_encoded','receipt["verified_files"]==1630','for profile in ("public48","wide8"):','before_after=inputs.finish()','result.update(status="PASS_COMPLETE_HISTORICAL_REFERENCE_BYTES_AND_SOURCE_ONLY"'],"complete historical validation before use");
has(ref,['current_native_executed=False','Torch_executed=False,archived_code_executed=False,full_current_private_custody=False','original.publication(historical,dict(path=fixed["consumer_path"],manifest=fixed["publication"]),original_inputs)','original.restore_encoded(root,restored,original_inputs,selection=select,expected_archive=fixed["archive"])','name.startswith(("public48-v2/","legacy65-wide8-package-v1/"))','"inputs/fixed48-reference.json","inputs/fixed65-wide8-reference.json"','"public48-v2/run_native.py","public48-v2/compare_component.py","legacy65-wide8-package-v1/run_native.py","legacy65-wide8-package-v1/compare_component.py"','ref["case_source"]==G.identity(case_raw)','row["spec"]==case and row["name"]==case["name"]','complete_original_reference_metadata={key:value for key,value in ref.items() if key!="rows"}','historical_physical_records_preserved=True,current_private_custody_reconstructed=False','for path,pin in original_inputs.items():inputs.read(path,pin)'],"historical exact reference/harness custody");
has(F["archive_reader.py"],['row["offset"]==len(data)','base64.b64decode(encoded[:-1],validate=True)','assert pin(data)==transport["archive"]','tarfile.open(fileobj=io.BytesIO(data),mode="r|xz")','member.isfile() and not member.issym() and not member.islnk() and member.uid==member.gid==member.mtime==0','index is None and pin(raw)==transport["index"]','assert name not in seen','with path.open("xb") as stream:stream.write(raw)','expected==seen','index["total_file_bytes"]==sum(row["bytes"] for row in seen.values())'],"unchanged full original1630-member restoration");
const b=F["build_admission.py"];
has(b,['c["candidate"]==G.SOURCE and c["functions"]==3870 and c["units"]==63 and c["Owner_source"]==config["Owner_source"]','c["native_execution_enabled"] is True and isinstance(c["source_preflight_actual_receipt"],dict) and bool(c["source_preflight_actual_receipt"])','c["expected_application_compiler_linker_children"]==128 and c["current_fresh_linker_native_children"]==8 and c["Owner_imports"]==21','C.ROOT==producer and C.SOURCE==G.SOURCE','registry["status"]=="PASS_COMPLETE_MAIN3870_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY" and registry["failed_phases"]==[]','registry["context"]==current_context','[r["phase"] for r in registry["phases"]]==list(R.NORMAL) and len(R.NORMAL)==7','(row["report_path"],row["producer_status"])==R.EXPECTED[phase]','old.check_receipt(row["process_receipt"],root/"processes"/phase)','row["argv"]==row["process_receipt"]["argv"]==argv and row["cwd"]==str(base) and row["timeout_seconds"]==1800','proof,source_binding=S.bind(root/"admission",base,c)','reports["source"]["complete_report"]["complete_source_proof"]==proof','reports["source"]["complete_report"]["complete_source_binding"]==source_binding','linker=L.rebind(root,base,upstream,c)','cold["complete_qualified_streamed_linker_pair"]==linker','cold["independently_produced_objects"]==126','partition[side]=S.check_partition(source,c,proof,candidate)','builds[side],physical[side]=old.check_native(output,c)','K.check_native_arguments(output,builds[side],c)','physical[side]==cold["physical_build_files"][side]','proof["complete_partition"]["current"]["complete_original_source_check"].items()','builds[side]["native_bytes"]==len(image_raw)','images["a"]["identity"]==images["b"]["identity"]','len(compared)==130 and compared==cold["complete_compared_files"]','sum(len(r["processes"]) for r in builds.values())==128','L.rebind(root,base,upstream,c)==linker and S.bind(root/"admission",base,c)==(proof,source_binding)','inputs.read(root/"run.json")==registry_raw','complete_fixed_inputs=inputs.finish(),complete_application_source_inputs=own.finish()'],"current source/tool/cold full consumer interface");
has(N["source.py"],['def originals(inputs, base, contract):','def check_partition(directory, contract, proof, candidate):','def bind(admission, base, contract):','return proof, binding','complete_source_proof=proof, complete_source_binding=binding,','prepared_dir / "partition"','prepared_dir / "independent-check-only"'],"original source producer fields consumed unchanged");
has(N["cold.py"],['def check_native_arguments(output, report, contract):','complete_partition_files=partitions','application_compiler_linker_children=total','complete_compared_files=compared, physical_build_files=snapshots','original_build_reports={side: identity(read(output / side / "native/build.json")[0])','separately_recorded_fresh_linker_children=8','independently_produced_objects=126','total == contract["expected_application_compiler_linker_children"] == 128'],'original cold producer exact population/field contract');
has(N["run.py"],['NORMAL = ("source", "linker-source", "toolchain", "streamed-a", "streamed-b", "linker-bind", "cold")','def command(phase, root, base, upstream, contract):','"source": ("admission/result.json", "PASS_MAIN3870_FROZEN63_SOURCE_ADMISSION_ONLY")','"cold": ("cold/result.json", "PASS_EXACT_MAIN3870_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY")'],'unchanged seven-stage registry API');
has(b,['for p in (source/"units/owners.hepta",output/"owners.hepta"):inputs.read(p,config["Owner_source"])','inputs.read(root/"admission/wide-source/prepared/partition/units/owners.hepta",config["Owner_source"])','inputs.read(root/"admission/wide-source/prepared/independent-check-only/owners.hepta",config["Owner_source"])','names=["heptatorch","runtime.hepta","manifest.json","link.request.bin"]+[r["name"]+suffix for r in builds["a"]["units"] for suffix in (".hepta",".o")]'],'six current Owner files and130 whole paired products');
const owner_paths=["cold/a/source/units/owners.hepta","cold/a/native/owners.hepta","cold/b/source/units/owners.hepta","cold/b/native/owners.hepta","admission/wide-source/prepared/partition/units/owners.hepta","admission/wide-source/prepared/independent-check-only/owners.hepta"];
need(owner_paths.length===6&&new Set(owner_paths).size===6,"six distinct recorded Owner output paths");
const ctl=F["controller.py"];
has(ctl,['base==producer/".toolchain/object-stream-baseline"','upstream==producer/".toolchain/hepta"','historical==producer/".toolchain/wide3870-historical-reference"','not gate.is_relative_to(producer) and not producer.is_relative_to(gate)','output==gate/"applications/wide48-8" and not output.exists()','c["execution_enabled"] is True','native["native_execution_enabled"] is True and native["candidate"]==G.SOURCE','set(outer)==set(c["context_keys"])','G.save(output/"outer-context.json"','receipt=P.execute(argv,directory,1800,cwd=producer)','original.check_receipt(receipt,directory)','G.save(directory/"controller-failure.json"','for stream in ("stdout","stderr")','row["terminal"][stream+"_sha256"]','for side in ("a","b"):','for profile in ("public48","wide8"):','if raw_native_path.is_file():','result["pure_comparison_attempted"]=True','if native_ok and pure_ok:','q["difference_count"]==0','q["audit"]==dict(process_attempts=0,Torch_import_attempts=0)','q["negative_controls"]==c["original_comparator_negative_controls"]','q["original14_qualified"] is False','G.save(target/"result.json",result);checkpoint()','initial_binding.pop("outer_context_input")','final_binding==initial_binding','complete=len(successes)==4 and all','totals==c["expected_populations"]["both_images"]','G.save(output/"report.json",report)'],"outer actual phases/case failures/custody");
sequence(ctl,['command("source"','command("reference-restoration"','command("image-admission"','for side in ("a","b"):','for profile in ("public48","wide8"):','native_ok=command','pure_ok=command','final_binding=B.admit','inputs.finish()','complete=len(successes)==4'],'both image/profile execution followed by final source rebind');
has(F["run_native.py"],['N.SOURCE==G.SOURCE and N.NATIVE is None','N.observe(binary,folder,case)','native_case_processes_actual','G.save','failed_cases'],'actual native observe entry rather than guarded old main');
has(F["public48/public_wire.py"],["env={'PATH':''}","deadline=time.monotonic()+120","extra,error=self.p.communicate(timeout=15)","need(self.p.returncode==0 and not error and not extra","need(pin(self.binary.read_bytes())==self.identity","process_memory_accessed=False"],"original empty-PATH public-wire lifetime and EOF");
has(F["observe_resource.py"],['rpath=sampler/"tools/ci/common2699_original_groups_v1/resource.py"','spath=sampler/"tests/current_runtime_process.py"','P.execute(argv,a.output/"control",1200,root=a.repository,group_output=a.output,limits=LIMITS)','resources["profile"]==LIMITS and resources["sample_count"]>0','resources["actual_process_resource_violation"] is None','original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged','not actual["failed_cases"] and actual["only_public_protocol_used"]'],'same complete original resource/process API');
has(F["basis-resource.py"],['def execute(argv, directory, timeout, root, group_output, limits):','receipt = module.execute(argv, directory, timeout, cwd=ROOT)','all_original_payloads_unchanged'] .filter(x=>x!=="all_original_payloads_unchanged"),"resource execute actual signature/cwd");

has(F["wide8/reader.py"],['sys.addaudithook(audit)','AUDIT=dict(process_attempts=0,Torch_import_attempts=0)','pure reader cannot import Torch','pure reader cannot launch a process','def decode_saved_frames(requests,responses,ledger,pid):','class SavedAdamDefaultReader:','FULL=FIELDS+("is_view","storage_hex")'],'original pure reader API and no backend execution');
const wf=F[wfPath];need(wd.workflow===wf&&wd.complete_original===wi.parent_workflow,"complete actual workflow equals exact derivation endpoint");
pin(wf,wd.workflow_identity,"whole final18-step workflow pin");
inverse(wi.parent_workflow,wd.complete_edits,wf,"workflow15-to18");
const oldStep=steps(wi.parent_workflow),newStep=steps(wf);
need(oldStep.steps.length===15&&newStep.steps.length===18,"exact old15/new18 actual step census");
eq(wd.old_to_new_steps,[0,1,2,4,6,7,8,9,10,11,13,14,15,16,17],"original step mapping with only3 insertions");
const changed=[];for(let i=0;i<oldStep.steps.length;i++){const at=wd.old_to_new_steps[i],same=oldStep.steps[i]===newStep.steps[at];if(!same)changed.push(i);workflow_bindings.push({original_ordinal:i+1,current_ordinal:at+1,unchanged:same,original:U.identity(oldStep.steps[i]),current:U.identity(newStep.steps[at])});}
eq(changed,[0,3],"only original checkout and pin-admission step changed");
need(workflow_bindings.filter(x=>x.unchanged).length===13,"thirteen complete original workflow steps byte-identical");
need(newStep.prefix.includes("    if: false\n")&&!/^[ ]{4}env:/m.test(wf),"job remains disabled and has no invalid job-level runner env");
has(newStep.prefix,['contents: "read"','timeout-minutes: 360','"tests/main3870_wide_adam_public48_8_v1/**"'],'unchanged permissions/job budget and own application trigger');
need(!wf.includes("continue-on-error: true")||count(wf,"continue-on-error: true")===2,"only original two upload retries continue on error");
const pinStep=newStep.steps[4],pinBegin=pinStep.indexOf("          pins = ")+17,pinEnd=pinStep.indexOf("\n          for name, pin in pins.items():");
need(pinBegin>=17&&pinEnd>pinBegin,"one exact complete current-source pin dictionary");
const actualPins=JSON.parse(pinStep.slice(pinBegin,pinEnd));
eq(actualPins,wd.complete_pins,"rendered current workflow exact201 pins");
need(Object.keys(actualPins).length===201&&Object.keys(wi.parent_pins).length===165,"201 current vs165 inherited pins");
const expectedPins={...wi.parent_pins};
for(const row of ready.production_files.filter(x=>x.path!==wfPath))expectedPins[row.path]={bytes:row.bytes,sha256:row.sha256};
eq(actualPins,expectedPins,"all inherited165 preserved plus36 new whole application files");
for(const name of Object.keys(wi.parent_pins).sort())eq(actualPins[name],wi.parent_pins[name],"every inherited current pin unchanged "+name);
for(const row of ready.production_files.filter(x=>x.path!==wfPath))eq(actualPins[row.path],{bytes:row.bytes,sha256:row.sha256},"every actual app source pinned in WF "+row.path);
for(const [name,p]of Object.entries(actualPins))need(!name.startsWith("/")&&!name.includes("\\")&&!name.split("/").some(x=>!x||x==="."||x==="..")&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[a-f0-9]{64}$/.test(p.sha256),"canonical current path and complete identity "+name);
eq(wd.historical_complete_files,h.complete_fixed_files,"complete82 historical pins separated from current201");
need(wd.current_pins===201&&wd.historical_pins===82,"separate current/historical declared counts");
for(const name of Object.keys(h.complete_fixed_files).sort())need(!Object.prototype.hasOwnProperty.call(actualPins,name),"historical relative file not silently mixed into producer pins "+name);
has(newStep.steps[0],[ns],"checkout includes whole new source directory");
has(newStep.steps[3],['ref: "7a83af5b59c72345a105bb5794c82289bce93e30"','path: ".toolchain/wide3870-historical-reference"','persist-credentials: false','tests/adam_scalar66_powcompat3811_v1/actual-v1'],'new fixed historical checkout');
has(newStep.steps[5],['len(records) == 82',"historical = root / '.toolchain/wide3870-historical-reference' / fixed['consumer_path']","path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode) and before.st_nlink == 1","all(getattr(before, k) == getattr(after, k) for k in fields)","dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest()) == pin",'archive_members_restored=False, native_executed=False, Torch_executed=False',"with target.open('xb') as stream:"],'all82 historical input whole physical readback before build');
need(newStep.steps[5].includes(U.identity(F["contract.json"]).sha256),"historical checker exact current application contract");
has(pinStep,["path = Path(name)","assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()} == pin, name","ast.parse(raw, filename=name)","compile(raw, name, 'exec', dont_inherit=True, optimize=0)","run.py --phase source"],"current input physical resolution and source-only admission");
const applicationStep=newStep.steps[12];
need(applicationStep===wd.complete_application_step,"exact full application step literal");
has(applicationStep,['always() && steps.cold.outcome == \'success\' && steps.wide_reference_inputs.outcome == \'success\'','tests/main3870_wide_adam_public48_8_v1/controller.py','--producer-root "$GITHUB_WORKSPACE"','--gate-root "$RUNNER_TEMP/hia-main3870-wide-adam"','--base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline"','--upstream "$GITHUB_WORKSPACE/.toolchain/hepta"','--historical-root "$GITHUB_WORKSPACE/.toolchain/wide3870-historical-reference"','--output "$RUNNER_TEMP/hia-main3870-wide-adam/applications/wide48-8"','--contract-sha256 '+U.identity(F["contract.json"]).sha256],'actual application CLI and prior-cold success gate');
has(newStep.steps[13],['if: "always()"',"run.py --phase custody"],"original always custody follows all application attempts");
has(newStep.steps[14],['if: "always()"','archive.py --base','--contract-sha256 '+U.identity(N["contract.json"]).sha256],"original full archive follows applications");
has(N["archive.py"],['names = files_below(root)','for name in names:','member = tarfile.TarInfo("evidence/" + name)','archive.addfile(member, io.BytesIO(raw))','raw == original and identity(raw) == row["identity"]','fact["stat"] == row["physical"]','save(output / "complete-archive.json", result)','export_reports(root, output)','MAX_FILE = 16 << 20','MAX_SELECTED = 64 << 20','MAX_ENCODED = 4 << 20','RAW_PART = 900000','root.rglob("*-failure.json")'],"whole archived application bytes and unchanged bounded inline export");
sequence(N["archive.py"],['names = files_below(root)','with tarfile.open(bundle, "x:gz"','with tarfile.open(bundle, "r:gz"','save(output / "complete-archive.json", result)','export_reports(root, output)'],"entire archive readback persists before bounded inline export");
need(!N["archive.py"].includes('intended = ["applications/'),"application full reports rely on whole artifact, not a newly widened inline population");
eq(wd.source_preflight_actual_receipt,null,"workflow derivation source receipt pending");eq(wd.actual_runtime_image,null,"workflow derivation runtime image pending");need(wd.execution_enabled===false&&wd.workflow_dispatched===false,"draft not dispatched by generator");
const observedCallOrder=["source-only application check","full historical archive restoration","same-workspace image admission","A/public48 native then pure","A/wide8 native then pure","B/public48 native then pure","B/wide8 native then pure","full final source/image rebind","original native custody","original complete archive"];
return {
schema:"heptatorch.wide3870.application-independent-interface-peer.result.v1",
status:"PASS_FINITE_SOURCE_INTERFACE_REVIEW",
subject:input.subject,
complete_source_input:U.identity(JSON.stringify(input)+"\n"),
checks:checks.length,complete_checks:checks,complete_source_clauses:clauses,
complete_derivations:derivations,complete_unchanged_function_bindings:function_bindings,
complete_workflow_step_bindings:workflow_bindings,
complete_actual_source_identities:currentRoster,
source,Owner_source:owner,source_only:true,actual_source_preflight_received_by_this_peer:false,
complete_runtime_source_loaded:false,Python_executed:false,HIA_VM_executed:false,
compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,
original_historical_archive_received:false,old879_native_peer_reexecuted:false,author490_controls_reexecuted:false,
current_workflow_steps:18,whole_original_steps_unchanged:13,new_steps:3,
current_source_pins:201,historical_complete_pins:82,application_files:36,
all_original_case_lexemes_preserved:true,all_original_comparison_predicates_preserved:true,
public_fields_compared_if_executed:12,historical_reference_fields_retained:14,
all_case_processes_expected_not_observed:112,all_native_build_children_expected_not_observed:128,
fresh_linker_children_expected_not_observed:8,
expected_original_populations:{profiles:profileCounts,per_image:per,both_images:both},
actual_counts:null,actual_runtime_image:null,actual_runtime_ELF:null,actual_runtime_stack:null,
complete_source_and_image_owner_paths:owner_paths,
required_actual_phase_order:observedCallOrder,
confirmed_production_interface_blockers:[],
scope_boundaries:[
"Finite whole-source and cross-file API review; no Python compiler or runtime program was executed.",
"The frozen draft has false execution flags, a false workflow job guard and null actual source/image/ELF/stack fields; activation is a separate exact derivation.",
"Historical references and their full original fourteen-field records require complete future archive restoration. Only the original twelve public fields are compared.",
"Whole gate TAR readback includes every application output and original failure. Existing bounded inline export is not a complete application-report transport.",
"Original426 option/domain cases and four historical one-ULP differences remain pinned evidence; no new execution or tolerance is claimed.",
"Original producer/linker qualification does not qualify these new3870 applications. All actual112 case processes,128 runtime builds and8 fresh linker children remain required."
]};
}