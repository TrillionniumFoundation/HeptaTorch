function reviewBool25RepairWholeProvenance(input,result,identity){
const checks=[];function need(v,name){if(!v)throw Error(name);checks.push({name,pass:true});}function id(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
const base="tests/bool_not25_existing_images3435_v1/",p=JSON.parse(result.files[base+"source-provenance.json"]);
for(const [name,chain] of Object.entries(p.complete_source_derivations)){
let raw=p.complete_original_files[name];need(typeof raw==="string","whole original "+name);
for(let stage=0;stage<chain.length;stage++){
const ledger=chain[stage],initial=raw;need(id(identity(raw),ledger.original),"whole stage input "+name+":"+stage);
for(let n=0;n<ledger.edits.length;n++){
const e=ledger.edits[n];need(id(identity(raw),e.before_source)&&raw.indexOf(e.before)===e.at&&raw.lastIndexOf(e.before)===e.at,"whole unique old context "+name+":"+stage+":"+n);
raw=raw.slice(0,e.at)+e.after+raw.slice(e.at+e.before.length);
need(id(identity(raw),e.after_source),"whole intermediate "+name+":"+stage+":"+n);
}
need(id(identity(raw),ledger.current),"whole stage output "+name+":"+stage);
let coordinate=raw,global=raw;
for(const e of ledger.edits.slice().reverse()){
need(coordinate.slice(e.at,e.at+e.after.length)===e.after,"inverse coordinates "+name);
coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);
const at=global.indexOf(e.after);need(at>=0&&global.lastIndexOf(e.after)===at,"inverse unique context "+name);
global=global.slice(0,at)+e.before+global.slice(at+e.after.length);
}
need(coordinate===initial&&global===initial,"both full stage inverses "+name+":"+stage);
}
need(raw===(result.files[base+name]??input.files[base+name]),"entire actual final derived file "+name);
}
for(const [name,literal] of Object.entries(p.complete_new_literal_files)){
need(id(identity(literal.content),literal.identity),"whole literal identity "+name);
need(literal.content===(result.files[base+name]??input.files[base+name]),"entire actual literal file "+name);
}
const before=JSON.parse(input.files[base+"contract.json"]),after=JSON.parse(result.files[base+"contract.json"]);
need(after.existing_image_reuse.compiler_or_linker_reexecution===false,"existing images only");
need(after.source_functions===before.source_functions&&JSON.stringify(after.source)===JSON.stringify(before.source),"same exact original HIA source");
for(const name of ["receipt_download.py","receipt_zip_reader.py","common.py","cases.py","native.py","replay.py","reference.py","qualify.py","fixtures.json","image_binding.py","archive.py","run.py","stage.py","cold_binding.py","observer.py","torch_case.py"]){
need(!Object.prototype.hasOwnProperty.call(result.files,base+name),"protected whole file unchanged "+name);
}
const orig=input.files[base+"receipt_materialize.py"],now=result.files[base+"receipt_materialize.py"];
const oldBody=orig.slice(orig.indexOf("def official(")),newBody=now.slice(now.indexOf("def official("));
need(newBody.replace("    R, rcode = load_download()",'    R, rcode = G.local("receipt_download.py")')===oldBody,"all official/artifact/ZIP/EOF logic byte exact after one loader call");
return {schema:"heptatorch.bool25.whole-source-independent-provenance-review.v1",status:"PASS_COMPLETE_SOURCE_ONLY",checks:checks.length,complete_checks:checks,source_derivation_files:Object.keys(p.complete_source_derivations).length,literal_files:Object.keys(p.complete_new_literal_files).length,original_failure_preserved:true,Python_executed:false,application_executed:false,qualification:"HOLD"};
}