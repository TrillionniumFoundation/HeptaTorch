function reviewOriginal94SourceInterfaces(input,built,U) {
  "use strict";
  const I=typeof U==="function"?U:U.identity,checks=[];
  const check=(ok,name)=>{if(!ok)throw Error(name);checks.push({name,pass:true});};
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const NS="tools/original94_combined3439_report_receive_v1",F=built.complete_files;
  const get=n=>F[NS+"/"+n],driver=get("receive.py"),reader=get("archive_reader.py"),contract=built.complete_contract;
  const defs=s=>{const m=[...s.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)],r={};for(let i=0;i<m.length;i++)r[m[i][1]]=s.slice(m[i].index,i+1<m.length?m[i+1].index:s.length);return r;};
  const a=defs(input.source_inputs.archive_reader.raw),b=defs(reader),d=defs(driver),old=defs(input.source_inputs.bool_driver.raw);
  check(Object.keys(d).length===16,"all16 declared receiving functions");
  for(const name of ["identity","pairs","parse","stable","dump","write","module","official"])
    check(d[name]===old[name],"full copied original bootstrap function "+name);
  for(const name of ["require","identity","pin","name","inflate_gzip","read_exact","materialize_and_receive"])
    check(a[name]===b[name],"full unchanged gzip/TAR function "+name);
  check(Object.keys(a).join("|")===Object.keys(b).join("|"),"same complete gzip/PAX API roster");
  check(get("original_zip.py")===input.source_inputs.zip.raw&&get("original_download.py")===input.source_inputs.download.raw,"two complete unchanged download/ZIP modules");
  const originalWriter=input.source_inputs.archive_source.raw;
  for(const x of ['tarfile.open(bundle, "x:gz", compresslevel=1)','tarfile.TarInfo("evidence/" + name)','member.uid = member.gid = member.mtime = 0','member.uname = member.gname = ""','physical=fact["stat"]','complete_application_contract=identity(contract_raw)','complete_workflow=identity(workflow_raw)'])
    check(originalWriter.includes(x),"exact original archive writer contract "+x);
  for(const x of ['heptatorch.int64-original94-combined3439.complete-attempted-evidence-archive.v1','archive["application_executed_by_archiver"] is False','archive["Torch_executed_by_archiver"] is False','archive["runtime_qualified_by_archiver"] is False','member.tobuf(tarfile.PAX_FORMAT, "utf-8", "surrogateescape")','actual_header == expected_header','observed == row["identity"]','P.read_stable(output.joinpath(*PurePosixPath(selected_name).parts), selected_pin)','dict(bytes=length, sha256=digest.hexdigest()) == inflated'])
    check(reader.includes(x),"complete metadata/byte interface "+x);
  check(d.archive.includes('A.materialize_and_receive(Z,inventory,outer/"complete-evidence.tar.gz",contract["gzip"],\n                                  contract["complete_original_file_count"],selected,cache,output/"selected")'),"all8 materialize parameters in original order");
  check(input.source_inputs.zip.raw.includes("def read_stable(path, expected=None):"),"passed Z exposes exact required stable-read API");
  check(d.archive.includes('rows,headers,payload_end,tar_extent=A.rows_and_extent(inventory,contract["complete_original_file_count"])'),"four-result rows/headers/extent API");
  check(d.main.includes("contract,Z,D,A,source_inputs=source_admission")&&d.source_admission.includes("return contract,Z,D,A,inputs"),"source-admission five-result API");
  check(d.main.includes("selected,zipped,tar=archive(Z,A,contract,zip_path,cache,output)")&&d.archive.includes("return selected,zipped,tar"),"three-result complete archive API");
  check(d.official.includes("metadata(contract,**result)")&&d.metadata.startsWith("def metadata(contract, run, jobs, artifacts, artifact):"),"four official metadata endpoint keys and exact method");
  check(d.metadata.includes('artifacts["total_count"]==len(artifacts["artifacts"])==2'),"original run has two artifacts, only fixed application one downloaded");
  check(d.source_admission.includes('len(expected)==327')&&Object.keys(contract.original_native_input_pins).length===327,"all327 actual original native contract input records");
  check(d.archive.includes('set(facts)==set(contract["original_native_input_pins"])')&&d.archive.includes('set(fact)=={"bytes","sha256","mode","stat"}'),"actual archive Inputs.finish full-field schema matches original common");
  const common=input.source_inputs.common_source.raw;
  check(common.includes('fact = dict(**identity(raw), mode=stat.S_IMODE(before.st_mode), stat=state(before))')
        &&common.includes('return self.facts'),"complete original native custody fact provenance");
  check(d.select.includes('any(name.startswith(prefix) for prefix in recipe["whole_process_files_below"])'),"all original selected process files without extension filtering");
  check(d.select.includes('row["identity"]==pin0')&&d.select.includes('need(matches,'),"whole fixed historical reports selected by actual inventory SHA");
  check(Object.keys(contract.original_report_pins).length===4&&contract.required_original_members.length===18,"four official-log report pins and eighteen whole named files");
  check(d.archive.includes('table[name]["identity"]==pin0')&&d.archive.includes('stable(output/"selected"/name,table[name]["identity"])'),"original known report pins and full selected saved-file readback");
  check(d.export.includes('stable(output/name,original["identity"])')
        &&d.export.includes('original["current_transport_physical"]'),"same selected identity and physical record through export");
  check(d.export.includes('cursor==len(raw)')&&d.export.includes('observed==encoded'),"every complete selected byte and every original encoded chunk once");
  check(d.export.indexOf("complete separately bounded transport plan")<d.export.indexOf("for row in initial:"),"entire export bound decided before first payload output");
  const q=input.source_inputs.qualifier_source.raw;
  for(const x of ['"complete_preparation"','"complete_side_reports"','"complete_child_report_pins"']){
    const rawKey=x.slice(1,-1);
    check(q.includes(rawKey+"=")&&d.cross_bind_reports.includes("["+x+"]"),"original complete qualification output field "+rawKey);
  }
  for(const key of ["native_Torch_tensor_field_comparisons","observed_native_processes","frames","complete_Owner_endpoints","Torch_executed_this_run"])
    check(q.includes(key)&&d.cross_bind_reports.includes(key),"original report count/scope field "+key);
  check(d.cross_bind_reports.includes("numerical_values_recomputed=False,Owner_replay_executed=False")&&d.cross_bind_reports.includes("original_qualifier_executed=False"),"report provenance check remains separate from numerical/runtime qualification");
  check(contract.limits.maximum_original_member_bytes===16777216
     &&contract.limits.maximum_selected_original_bytes===67108864
     &&contract.limits.maximum_total_export_bytes===100663296
     &&contract.limits.maximum_encoded_characters===16777216
     &&contract.limits.maximum_complete_TAR_proof_bytes===67108864
     &&contract.limits.maximum_part_bytes===900000
     &&contract.limits.maximum_original_stream_bytes===1048576
     &&contract.limits.chunk_characters===16384,"explicit original-file/generated-proof/complete-transport limits");
  check(d.export.includes('name=="complete-TAR-readback.json" else limits["maximum_original_member_bytes"]'),"64MiB generated-header-proof exception cannot enlarge any original payload");
  const lock=JSON.parse(get("source-lock.json"));
  check(Object.keys(lock.files).length===22,"all22 executing/original input files including four frozen log parts");
  for(const [path,pin]of Object.entries(lock.files)){
    if(Object.hasOwn(F,path))check(same(I(F[path]),pin),"whole source-lock file "+path);
    else{const r=built.external_files.find(x=>x.path===path);check(r&&same({bytes:r.bytes,sha256:r.sha256},pin),"original frozen log-part identity "+path);}
  }
  const w=built.complete_workflow,steps=w.jobs.receive.steps;
  check(steps.length===5&&w.permissions.contents==="read"&&w.permissions.actions==="read","five read-only workflow steps");
  check(steps[0].with["sparse-checkout"]===NS+"\n"&&steps[0].with["persist-credentials"]===false,"isolated exact source checkout");
  check(steps[2].run.includes("--source-lock-sha256 "+I(get("source-lock.json")).sha256)&&steps[2].run.includes("python3.12 -I -S -B"),"actual isolated CLI/whole lock parameter");
  check(steps[2].env.GH_TOKEN==="$"+"{{ github.token }}","read token supplied only by action environment");
  check(steps[3].if==="always()"&&steps[3].uses==="actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02","all attempted output always preserved");
  check(!steps[3].with.path.includes("report-cache"),"large original TAR/ZIP cache kept outside report artifact");
  check(d.main.includes('result["failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())')&&d.main.includes('finally:\n        dump(output/"result.json",result)'),"complete first failure retained in finally");
  for(const [path,raw]of Object.entries(F))check(same(I(raw),built.complete_result.complete_production_identities[path]),"complete final produced file identity "+path);
  return {schema:"heptatorch.original94-receiver-source-interface-review.v1",
    status:"PASS_LIMITED_SOURCE_INTERFACES_ACTUAL_RECEIPT_PENDING",
    checks,check_count:checks.length,complete_original_input_identities:Object.fromEntries(Object.entries(input.source_inputs).map(([n,r])=>[n,{bytes:r.pin.bytes,sha256:r.pin.sha256}])),
    scope:{actual_archive_downloaded:false,whole_old_log_reread_this_review:false,
      original94_native_reexecuted:false,original_qualifier_reexecuted:false,Python_executed:false,
      generic_ZIP_controls_reexecuted:false,retained_gzip_controls_executed_by_this_review:false,
      synthetic_controls_defined_for_eventual_CI:{positive:2,rejection:8},
      no_old_profiles_changed:true,qualification:"HOLD"},
    interpretation:"Whole raw report delivery and cross-bound original outcomes only; actual fixed ZIP/GZIP/manifest compatibility remains pending."
  };
}
