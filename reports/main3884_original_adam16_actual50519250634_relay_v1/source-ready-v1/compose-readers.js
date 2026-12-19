function composeOriginal16SuccessRelayReaders(input,U){
"use strict";
const need=(ok,label)=>{if(!ok)throw Error("original16 success relay source: "+label);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const files={},ledgers=[],checks=[];
for(const [name,row]of Object.entries(input.sources)){
 need(typeof row.raw==="string"&&same(U.identity(row.raw),row.identity),"complete source "+name);
 checks.push({label:"complete source "+name,pass:true,identity:row.identity});
}
function replaceOne(raw,before,after,label){
 need(before!==after&&raw.split(before).length===2,"one exact full before image "+label);
 const at=raw.indexOf(before),out=raw.slice(0,at)+after+raw.slice(at+before.length);
 need(out.slice(at,at+after.length)===after&&out.slice(0,at)+before+out.slice(at+after.length)===raw,"complete coordinate inverse "+label);
 return {out,row:{label,offset:at,before,after,before_identity:U.identity(before),after_identity:U.identity(after)}};
}
function def(raw,name){
 const start=raw.indexOf("def "+name+"(");need(start>=0&&raw.indexOf("def "+name+"(",start+1)<0,"one complete function "+name);
 let end=raw.indexOf("\ndef ",start+1);if(end<0)end=raw.indexOf('\nif __name__ == "__main__":',start+1);
 if(end<0)end=raw.length;return raw.slice(start,end);
}
function patch(path,parent,edits){
 let raw=parent;const rows=[];
 for(const e of edits){const r=replaceOne(raw,e.before,e.after,e.label);raw=r.out;rows.push(r.row);}
 let inv=raw;for(const e of [...rows].reverse()){need(inv.slice(e.offset,e.offset+e.after.length)===e.after,"reverse coordinate exact "+e.label);inv=inv.slice(0,e.offset)+e.before+inv.slice(e.offset+e.after.length);}
 need(inv===parent,"entire parent inverse "+path);
 files[path]=raw;ledgers.push({path,parent_identity:U.identity(parent),result_identity:U.identity(raw),edits:rows,whole_inverse_exact:true});
}
const old=input.sources["old-receive"].raw;
let valid=def(old,"validate_metadata");
const replacements=[
 ['== ("completed", "failure")','== ("completed", "success")'],
 ['== len(artifacts["artifacts"]) == 2','== len(artifacts["artifacts"]) == 1'],
 ['original_run_conclusion="failure"','original_run_conclusion="success"'],
 ['original_job_conclusion="failure"','original_job_conclusion="success"'],
 ['exact original failed terminal run and attempt','exact original successful terminal run and attempt'],
 ['exact original failed producing job','exact original successful producing job'],
 ['whole original two-artifact metadata page and exact selected application artifact','whole original single-artifact metadata page and exact selected evidence artifact']
];
for(const [a,b]of replacements){need(valid.includes(a),"complete metadata before token "+a);valid=valid.split(a).join(b);}
const avail=def(old,"original_case_availability").replace("heptatorch.adam16.actual50498695624.original-case-file-availability.v1",
 "heptatorch.main3884.original-adam16.actual50519250634.original-case-file-availability.v1");
const afterMain=input.authored.main.trimEnd()+"\n";
const oldTail=old.slice(old.indexOf("def main():"));
patch("receive.py",old,[
 {label:"explicit nested successful archive description",before:'"""Receive the one fixed failed Adam16 application ZIP; execute no archived code."""',after:'"""Receive only the fixed successful3884 original16 archive and its complete custody; execute no archived code."""'},
 {label:"new fixed profile namespace and exact original paths",before:'PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")\n',after:'PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")\n\n'+input.authored.globals},
 {label:"current fixed source admission",before:def(old,"source_proof"),after:input.authored.source_proof.trimEnd()+"\n\n"},
 {label:"exact new successful official source tuple and complete single artifact",before:def(old,"validate_metadata"),after:valid},
 {label:"only availability schema moves; original seven-file paths retained",before:def(old,"original_case_availability"),after:avail},
 {label:"two explicit transport windows retain every original cap",before:def(old,"build_exports"),after:input.authored.build_exports.trimEnd()+"\n\n"},
 {label:"exact outer then original16 inner archive and complete readbacks",before:oldTail,after:afterMain}
]);
const archive=input.sources["old-archive-reader"].raw;
const start=archive.indexOf('    require(archive["schema"]'),end=archive.indexOf('    rows = archive["complete_files"]',start);
need(start>=0&&end>start,"full manifest admission block");
const oldGate=archive.slice(start,end);
const outerGate='    require(archive["schema"] == "heptatorch.main3884.streamed-linker.complete-attempted-native-evidence-archive.v1"\n'
+'            and archive["status"] == "PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"\n'
+'            and archive["independent_every_payload_readback"] is True\n'
+'            and archive["all_original_payloads_unchanged"] is True\n'
+'            and archive["earlier_failure_conclusions_changed"] is False\n'
+'            and archive["application_executed"] is False and archive["Torch_executed"] is False\n'
+'            and archive["runtime_qualified"] is False and archive["qualification"] == "HOLD",\n'
+'            "exact original outer custody fields without transferring application qualification")\n';
const innerGate=oldGate.replace("heptatorch.main3777-adam-order.complete-application-archive.v1","heptatorch.main3884-original-adam16.complete-application-archive.v1")
.replace('archive["original_application_status"] == "INCOMPLETE_OR_FAILED"','archive["original_application_status"] == "PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES"')
.replace('archive["original_application_qualification"] == "HOLD"','archive["original_application_qualification"] == "ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY"')
.replace("original successful custody status retains the failed application outcome","exact successful current3884 original16 custody preserves its reported application scope");
const oldControl=archive.slice(archive.indexOf('    archive = dict(schema=',archive.indexOf('def controls():')),archive.indexOf('    stream = io.BytesIO()',archive.indexOf('def controls():')));
const outerControl=oldControl.replace("heptatorch.main3870.streamed-linker.complete-attempted-native-evidence-archive.v1","heptatorch.main3884.streamed-linker.complete-attempted-native-evidence-archive.v1");
const innerControl='    archive = dict(schema="heptatorch.main3884-original-adam16.complete-application-archive.v1",\n'
+'        status="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE",\n'
+'        independent_every_payload_readback=True, all_original_payloads_unchanged=True,\n'
+'        earlier_failure_conclusions_changed=False,\n'
+'        original_application_status="PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES",\n'
+'        original_application_qualification="ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY",\n'
+'        application_execution_attempted=True, actual_Torch_reexecuted=False,\n'
+'        qualification="TRANSPORT_ONLY", complete_files=rows)\n';
for(const [path,gate,control]of [["outer_archive_reader.py",outerGate,outerControl],["inner_archive_reader.py",innerGate,innerControl]])
 patch(path,archive,[{label:"exact manifest metadata domain",before:oldGate,after:gate},{label:"synthetic fixture uses the same exact metadata domain; controls not executed here",before:oldControl,after:control}]);
for(const name of ["original_download_codec.py","original_zip_receiver.py"])files[name]=input.sources[name].raw;
return {schema:"heptatorch.main3884.original16.success-relay-reader-composition.v1",complete_files:files,complete_edits:ledgers,
 checks,all_existing_binary_readers_unchanged_except_declared_metadata_domain:true,
 old_failed_relay_unchanged:true,Python_executed:false,archive_received:false,qualification:"SOURCE_ONLY"};
}