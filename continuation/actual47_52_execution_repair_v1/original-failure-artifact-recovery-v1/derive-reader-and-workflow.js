function deriveOriginalPublicFailureReader(I,B,H) {
 const checks=[];
 function need(ok,label){checks.push({label,passed:!!ok});if(!ok)throw Error(label);}
 function ident(raw){return H.identity(raw);}
 function read(pin){const raw=B[pin.blob_sha];need(typeof raw==="string","whole input present "+pin.path);
   const id=ident(raw);need(["blob_sha","bytes","sha256"].every(k=>id[k]===pin[k]),"whole input identity "+pin.path);return raw;}
 need(I.schema==="heptatorch.original-public-failure-reader-derivation-input.v1","fixed derivation schema");
 const fixedRaw=read(I.runtime_input),fixed=JSON.parse(fixedRaw);
 need(fixed.repository==="TrillionniumFoundation/HeptaTorch"&&fixed.run_id===51083455024&&fixed.job_id===157734332615&&fixed.original_head==="a455c31d95a7ee1aafd9c1c850b2c1312d66468c","original exact failed execution");
 need(fixed.artifact.id===17569901946&&fixed.artifact.bytes===15368499780&&fixed.artifact.sha256==="1b6f28751b439431f8e8ea265b5a5655076ef73f5e3edff5aa5d1d506a821741","exact original whole ZIP");
 need(fixed.member_prefix==="hia-training4005-scalar-public/51083455024-1/","actual original upload LCA");
 const projection=read(fixed.projection_source);
 need(projection.includes('def projection(report):')&&projection.includes('"complete_original_runner"')&&projection.includes('PROJECTION_LIMIT = 2 << 20'),"unchanged complete projection producer");
 for(const [name,row] of Object.entries(fixed.original_source_snapshots)){
  const raw=read(row.frozen),id=ident(raw);
  need(["blob_sha","bytes","sha256"].every(k=>id[k]===row.original_at_a455[k]),"whole copied actual-head source "+name);
 }
 const files=[];
 for(const row of I.files){
  const before=read(row.before),edits=row.edits;let after=before;
  need(edits.length===(row.role==="reader"?12:17),"fixed minimal span count "+row.role);
  for(const e of edits){need(Number.isInteger(e.offset)&&e.offset>=0,"nonnegative span "+e.label);
   need(after.slice(e.offset,e.offset+e.before.length)===e.before,"exact original span "+e.label);
   after=after.slice(0,e.offset)+e.after+after.slice(e.offset+e.before.length);}
  const afterId=ident(after);need(["blob_sha","bytes","sha256"].every(k=>afterId[k]===row.after[k]),"complete derived after "+row.role);
  let inverse=after;for(const e of [...edits].reverse()){
    need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,"exact inverse span "+e.label);
    inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
  need(inverse===before,"complete original file inverse "+row.role);
  files.push({role:row.role,before_pin:row.before,after_pin:row.after,complete_before:before,complete_after:after,
   complete_inverse:inverse,edits,whole_before_after_inverse_verified:true});
 }
 const reader=files.find(x=>x.role==="reader"),workflow=files.find(x=>x.role==="workflow");
 function top(raw,name){const exp=new RegExp("^(?:def|class) "+name+"[(:]","m"),m=exp.exec(raw);need(!!m,"whole Python definition "+name);
  const rest=raw.slice(m.index),next=/\n(?:def|class) [A-Za-z_][A-Za-z_0-9]*[(:]/.exec(rest.slice(1));
  const end=next?m.index+1+next.index+1:raw.indexOf('\n\nif __name__',m.index);
  return raw.slice(m.index,end<0?raw.length:end).trimEnd();}
 for(const name of ["identity","decode","json_bytes","save","NoRedirect","api_read","artifact_location","bind_identity"])
   need(top(reader.complete_before,name)===top(reader.complete_after,name),"original whole helper unchanged "+name);
 need(top(reader.complete_before,"download_archive")===top(reader.complete_after,"download_archive").replace("time.monotonic() + 2400","time.monotonic() + 1200"),"download helper only bounded deadline changes");
 need(reader.complete_after.includes("MAX_ARCHIVE = 16 << 30")&&15368499780<16*2**30&&reader.complete_after.includes('shutil.disk_usage(destination.parent).free > expected["bytes"] + (256 << 20)'),"actual archive fits bound with unchanged real disk guard");
 need(reader.complete_after.includes('reference_environment_report(custody_raw')&&reader.complete_after.includes('raw_environment_values_emitted=False')&&reader.complete_after.includes('later_unsaved_actual_process_reconstructed=False'),"recorded original receipt scope only");
 need(reader.complete_after.includes('need(run["id"] == I["run_id"]')&&reader.complete_after.includes('need(job["id"] == I["job_id"]')&&reader.complete_after.includes('artifact["digest"] == "sha256:" + I["artifact"]["sha256"]'),"actual run job archive strict gates");
 need(reader.complete_after.includes('selected_member(archive, member, output, role, report, False)')&&reader.complete_after.includes('runner == expected')&&reader.complete_after.includes('stream_identity["sha256"] == runner[stream + "_sha256"]'),"complete original runner and streams exact binding");
 need(!reader.complete_after.includes('subprocess')&&!reader.complete_after.includes('extractall')&&!reader.complete_after.includes('os.system('),"no experiment execution or automatic ZIP extraction");
 need((workflow.complete_after.match(/- name:/g)||[]).length===4&&workflow.complete_after.includes("timeout-minutes: 60")&&workflow.complete_after.includes("cancel-in-progress: false"),"four finite readonly workflow stages");
 need((workflow.complete_after.match(/GH_TOKEN:/g)||[]).length===1&&workflow.complete_after.includes("  contents: read\n  actions: read"),"only download step Actions read credential");
 const pinLine=workflow.complete_after.split("\n").find(x=>x.trim().startsWith("pins = "));
 const wholePins=JSON.parse(pinLine.trim().slice(7));
 need(wholePins.length===I.runtime_pins.length,"complete workflow source population");
 for(const pin of I.runtime_pins)need(wholePins.some(x=>["path","blob_sha","bytes","sha256"].every(k=>x[k]===pin[k])),"exact complete runtime pin in workflow "+pin.path);
 need(workflow.complete_after.includes("--input-sha256 "+I.runtime_input.sha256),"complete actual input CLI identity");
 need(workflow.complete_after.includes("if: always()")&&workflow.complete_after.includes("compression-level: 0")&&workflow.complete_after.includes("include-hidden-files: true"),"whole selected originals retained even on failure");
 return {schema:"heptatorch.original-public-failure-reader-complete-derivation.v1",input:ident(JSON.stringify(I,null,2)+"\n"),
  checks,check_count:checks.length,files,actual_runtime_input:I.runtime_input,actual_runtime_pins:I.runtime_pins,
  execution_scope:{whole_Javascript_forward_inverse_executed:true,CPython_executed:false,
   downloaded_original_artifact:false,reran_original_compiler:false,reran_original_native:false,
   reran_original_Torch:false,original_failure_reclassified:false,numerical_qualification_granted:false}};
}