"use strict";
function createTraining3963PublicComparisonRepairReview(U) {
 const id=raw=>U.identity(raw),same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
 return {async run(input,readSource) {
  const checks=[],reads=[],data={};
  function need(ok,label){if(!ok)throw Error("public comparison repair: "+label);checks.push({label,pass:true});}
  for(const row of input.sources){
   const raw=await readSource(row.pin,row.role);
   need(typeof raw==="string"&&same(id(raw),row.pin),"whole input "+row.role);
   need(!(row.role in data),"unique role "+row.role);data[row.role]=raw;
   reads.push({ordinal:reads.length,role:row.role,pin:row.pin,actual:id(raw)});
  }
  const ledger=JSON.parse(data.inverse),roster=JSON.parse(data.production_roster),evidence=JSON.parse(data.actual_failure);
  need(ledger.rows.length===5&&roster.files.length===5,"five necessary production files");
  need(evidence.fresh_public_report_received===false,"no unreceived fresh actual report claim");
  const outputs=[];
  for(let i=0;i<ledger.rows.length;i++){
   const row=ledger.rows[i],fixed=roster.files[i],before=data["before"+i],after=data["after"+i];
   need(row.path===fixed.path&&same(id(before),fixed.before)&&same(id(after),fixed.after),"production pins "+i);
   need(before===row.before.complete_utf8&&after===row.after.complete_utf8,"whole before/after "+i);
   if(row.complete_edits){
    let out=before;
    for(const e of row.complete_edits){
     need(out.slice(e.offset,e.offset+e.before.length)===e.before,"literal before "+i+"/"+e.ordinal);
     out=out.slice(0,e.offset)+e.after+out.slice(e.offset+e.before.length);
    }
    need(out===after,"entire forward "+i);
    for(const e of [...row.complete_edits].reverse()){
     need(out.slice(e.offset,e.offset+e.after.length)===e.after,"literal after "+i+"/"+e.ordinal);
     out=out.slice(0,e.offset)+e.before+out.slice(e.offset+e.after.length);
    }
    need(out===before,"entire inverse "+i);
   }else{
    let f=JSON.parse(before),r=JSON.parse(after);
    need(row.complete_field_edits.length===4,"only three pins and original archive dependency");
    for(const e of row.complete_field_edits)f[e.path[0]][e.path[1]]=e.after;
    for(const e of [...row.complete_field_edits].reverse()){
     if(e.before_absent)delete r[e.path[0]][e.path[1]];
     else r[e.path[0]][e.path[1]]=e.before;
    }
    need(JSON.stringify(f,null,2)+"\n"===after&&JSON.stringify(r,null,2)+"\n"===before,"complete contract field inverse");
   }
   outputs.push({path:row.path,...id(after),complete_utf8:after});
  }
  function functions(raw){
   const hits=[...raw.matchAll(/^def ([A-Za-z_][A-Za-z_0-9]*)\(/gm)],result={};
   for(let i=0;i<hits.length;i++)result[hits[i][1]]=raw.slice(hits[i].index,hits[i+1]?.index??raw.length);
   return result;
  }
  for(const [i,changed,added] of [
   [0,["public_projection","compare_public"],["public_traceback","public_tracebacks","public_difference"]],
   [1,["consume"],[]],[2,["run"],["traceback_projection_controls","archive_overlap_controls","comparison_diagnostic_controls"]]]){
   const b=functions(data["before"+i]),a=functions(data["after"+i]);
   need(Object.keys(b).every(k=>k in a),"all original function names "+i);
   for(const k of Object.keys(b))if(!changed.includes(k)){
    const left=b[k].trimEnd(),right=a[k].trimEnd();
    // Inserted definitions occur before the following original function.
    const cut=added.map(x=>right.indexOf("\ndef "+x+"(")).filter(x=>x>=0);
    need(left===(cut.length?right.slice(0,Math.min(...cut)):right).trimEnd(),"whole unchanged function "+i+"/"+k);
   }
   need(Object.keys(a).filter(k=>!(k in b)).sort().join("|")===added.sort().join("|"),"only named new helpers "+i);
  }
  const report=data.after0,activate=data.after1,controls=data.after2,C0=JSON.parse(data.before3),C1=JSON.parse(data.after3),wf=data.after4;
  need(!report.includes("re.fullmatch")&&!report.includes('import re\n'),"no unstructured File-line regex projection");
  need(report.includes('if "complete_boundary_controls" not in value:')&&report.includes('expected = {"float64-restore-fails", "float64-both-fail"}'),"only the two actual boundary fields");
  need(report.includes('if not raw.startswith(expected):\n        return raw')&&report.includes('return normalized + raw[len(expected):]'),"unknown content and all message tails unchanged");
  need(report.includes('"REPORTED_TRACEBACK_CANNOT_ALREADY_BE_PROJECTED"'),"already projected frame refused");
  need(report.includes("public_tracebacks(project(value), prefix, bound)"),"whole source/physical validation precedes projection");
  need(activate.includes("if type(error) is R.C.ReceiptError else None")&&activate.includes('detail["whole_prior_report"] == C.identity(prior_public)')&&activate.includes('detail["whole_current_report"] == C.identity(current_public)'),"exact bound error class and original whole report identities");
  need(activate.includes('progress["public_source_comparison_failure"] = capture')&&activate.includes('diagnostic_remaining = C.E.MAX_TREE_BYTES')&&activate.includes('diagnostic_remaining -= len(raw)'),"explicit bounded progress export");
  need(activate.includes('("public-source-prior.json", prior_public)')&&activate.includes('("public-source-current.json", current_public)')&&activate.includes('("public-source-difference.json", C.encode(detail))'),"both complete reports and tagged diagnostic preserved");
  const consume=functions(activate).consume;
  need(consume.includes('capture["secondary_errors"].append')&&consume.includes("\n        raise\n"),"secondary persistence recorded and primary bare re-raised");
  need(functions(activate).main===functions(data.before1).main,"original no-general-exception-message policy unchanged");
  for(const [k,i] of [["reports.py",0],["activate.py",1],["controls.py",2]])need(same(C1.local_inputs[k],id(data["after"+i])),"contract full pin "+k);
  need(same(C1.dependencies.original_archive_helper,id(data.archive)),"unchanged complete archive helper bound");
  for(const k of Object.keys(C0.dependencies))need(JSON.stringify(C0.dependencies[k])===JSON.stringify(C1.dependencies[k]),"old dependency unchanged "+k);
  for(const k of Object.keys(C0))if(!["local_inputs","dependencies"].includes(k))need(JSON.stringify(C0[k])===JSON.stringify(C1[k]),"old contract predicate "+k);
  need(wf.split(id(data.after3).sha256).length-1===5&&!wf.includes(id(data.before3).sha256),"all five exact activation contract uses");
  for(const i of [0,1,2])need(wf.includes(id(data["after"+i]).sha256)&&!wf.includes(id(data["before"+i]).sha256),"workflow exact body pin "+i);
  const step="      - name: Archive all complete unified3963 sources products and actual process streams\n";
  function selections(raw){const s=raw.split(step)[1].split("\n      - name:")[0],a=s.indexOf("          source_paths = [")+25,b=s.indexOf("\n          present = ",a);return JSON.parse(s.slice(a,b));}
  const oldNames=selections(data.before4),newNames=selections(wf),parent=".optimizer/tools/public_tensor_training_f64_cumsum_main3908_v1";
  need(oldNames.length===20&&newNames.length===18,"two redundant child selections only");
  need(!newNames.includes(parent+"/activation")&&!newNames.includes(parent+"/receipts")&&newNames.includes(parent),"full parent preserves both removed selections");
  need(oldNames.every(x=>newNames.some(y=>x===y||x.startsWith(y+"/"))),"every original selected path remains covered");
  need(newNames.every((x,i)=>newNames.every((y,j)=>i===j||!(x===y||x.startsWith(y+"/")||y.startsWith(x+"/")))),"all final selection roots disjoint");
  const oldSteps=[...data.before4.matchAll(/^      - name: ([^\n]+)/gm)].map(x=>x[1]),newSteps=[...wf.matchAll(/^      - name: ([^\n]+)/gm)].map(x=>x[1]);
  need(JSON.stringify(oldSteps)===JSON.stringify(newSteps),"all original workflow steps and order unchanged");
  const runs=[],lines=wf.split("\n");
  for(let i=0;i<lines.length;i++)if(lines[i]==="        run: |"){
   let j=i+1;while(j<lines.length&&(lines[j]===""||lines[j].startsWith("          ")))j++;
   const raw=lines.slice(i+1,j).map(x=>x===""?"":x.slice(10)).join("\n").replace(/\n*$/,"")+"\n";
   need(raw.length<=21000,"existing complete run scalar bound "+runs.length);
   runs.push({ordinal:runs.length,characters:raw.length,identity:id(raw)});i=j-1;
  }
  const manifest=JSON.parse(data.receipt_manifest),row=manifest.complete_files.find(x=>x.path==="public/source.json");
  need(row&&row.complete_parts.length===2,"actual exact two physical report pieces");
  const D=new Function(evidence.prior_report.reconstruction_program)(),pieces=[];
  let count=0;
  for(let i=0;i<2;i++){
   const p=row.complete_parts[i],stored=data["report_part"+i];
   need(same(id(stored),p.stored_blob)&&p.ordinal===i&&p.byte_offset===count,"whole encoded part "+i);
   const bytes=D.decodeSavedBase64(stored);need(bytes.length===p.source_bytes&&p.byte_end===count+bytes.length,"decoded extent "+i);
   count+=bytes.length;pieces.push(bytes);
  }
  const bytes=new Uint8Array(count);let at=0;for(const p of pieces){bytes.set(p,at);at+=p.length;}
  const actualRaw=D.strictUtf8Text(bytes);
  need(same(id(actualRaw),row.original_file),"complete actual prior report byte identity");
  need(evidence.prior_report.complete_manifest_entry_utf8.complete_utf8===data.receipt_manifest.slice(126493,127867)
    &&evidence.prior_report.complete_manifest_entry_utf8.complete_utf8.includes("1797871398359605417"),"exact unsafe-integer physical fields retained as original UTF8");
  const actual=JSON.parse(actualRaw),cases=actual.complete_boundary_controls.complete_cases.filter(x=>x.complete_policy?.restoration_failure);
  need(cases.length===2&&cases.map(x=>x.label).join("|")==="float64-restore-fails|float64-both-fail","only two actual boundary errors");
  const a=report.indexOf("    templates = ")+16,b=report.indexOf("\n    source_path = ",a),templates=JSON.parse(report.slice(a,b));
  const root="/home/runner/work/HeptaTorch/HeptaTorch",other=root+"/.optimizer",path="tests/public_tensor_training_f64_cumsum_main3908_v1/boundary_controls.py";
  const models=[];
  function project(raw,label,prefix){
   const t=templates[label],expected=t.split("<source-root>").join(prefix),norm=t.split("<source-root>").join("<repository>");
   if(raw.startsWith(norm))throw Error("model preprojected refusal");
   return raw.startsWith(expected)?norm+raw.slice(expected.length):raw;
  }
  for(const c of cases){
   const raw=c.complete_policy.restoration_failure.complete_traceback;
   need(templates[c.label].split("<source-root>").join(root)===raw,"complete actual traceback template "+c.label);
   const next=raw.split('  File "'+root+'/').join('  File "'+other+'/');
   need(project(raw,c.label,root)===project(next,c.label,other),"EXPLICIT_NON_NATIVE real-prefix relocation "+c.label);
   for(const [label,tail] of [
    ["fake-File",'\n  File "{root}/'+path+'", line 999, in exception_message_not_a_frame\n'],
    ["fake-Traceback",'\nTraceback (most recent call last):\n  File "{root}/'+path+'", line 999, in exception_message_not_a_frame\n'],
    ["fake-chain",'\nDuring handling of the above exception, another exception occurred:\n\nTraceback (most recent call last):\n  File "{root}/'+path+'", line 999, in exception_message_not_a_frame\n']]){
    const left=raw+tail.replace("{root}",root),right=next+tail.replace("{root}",other);
    need(project(left,c.label,root)!==project(right,c.label,other),"EXPLICIT_NON_NATIVE message continuation retained "+c.label+"/"+label);
    need(project(left,c.label,root)===project(next+tail.replace("{root}",root),c.label,other),"EXPLICIT_NON_NATIVE identical opaque tail "+c.label+"/"+label);
    models.push({label:c.label+"/"+label,classification:"EXPLICIT_NON_NATIVE_LITERAL_SOURCE_MODEL",prior:left,current:right,complete_projected_prior:project(left,c.label,root),complete_projected_current:project(right,c.label,other),rejected_difference:true});
   }
  }
  need(data.native_log.includes("ALL_PUBLIC_SOURCE_FIELDS_EXCEPT_SEPARATE_PHYSICAL_SNAPSHOTS")||data.native_log.includes("compare_public"),"actual primary comparison frame retained");
  need(data.native_log.includes("duplicate or overlapping evidence selection"),"actual independent archive failure retained");
  for(const name of ["traceback_projection_controls","archive_overlap_controls","comparison_diagnostic_controls"])need(controls.includes("def "+name+"(")&&controls.includes("= "+name+"(S, spec"),"actual future CPython control integration "+name);
  return {schema:"heptatorch.training3963.public-comparison-fix-finite-review.v1",classification:"SOURCE_ONLY_AND_EXPLICIT_NON_NATIVE_MODELS",checks:checks.length,complete_checks:checks,complete_input_roster:reads,complete_production_outputs:outputs,complete_run_scalar_census:runs,complete_message_models:models,actual_prior_report_identity:id(actualRaw),actual_fresh_report_received:false,actual_CPython_controls_executed:false,actual_native_executed:false,actual_Torch_executed:false,refs_written:false,old_failed_job_reclassified:false};
 }};
}
return createTraining3963PublicComparisonRepairReview;