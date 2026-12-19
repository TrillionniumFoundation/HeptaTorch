function buildSaved6ApplicationPeerInput(raws,manifest,identity){
 "use strict";
 const need=(ok,message)=>{if(!ok)throw Error("Saved6 peer full input: "+message);};
 need(manifest.schema==="heptatorch.saved6-native22.independent-peer-full-inputs.v1"&&manifest.repository==="TrillionniumFoundation/HeptaTorch","fixed schema/repository");
 const rows=manifest.full_inputs;
 need(rows.length===20&&new Set(rows.map(r=>r.role)).size===rows.length&&Object.keys(raws).length===rows.length,"entire exact20 role population");
 for(const row of rows){
  need(/^[0-9a-f]{40}$/.test(row.blob)&&typeof raws[row.role]==="string","whole immutable Git blob "+row.role);
  need(JSON.stringify(identity(raws[row.role]))===JSON.stringify({bytes:row.bytes,sha256:row.sha256}),"whole bytes/SHA "+row.role);
 }
 const parse=role=>JSON.parse(raws[role]),entry=role=>{const row=rows.find(r=>r.role===role);return {raw:raws[role],pin:role==="original_gate_workflow"?{path:row.path,blob:row.blob,bytes:row.bytes,sha256:row.sha256,kind:"production"}:{blob:row.blob,bytes:row.bytes,sha256:row.sha256}};};
 const independent_gate_pins={};
 for(const n of ["common","source","run","cold","contract"]){const key=n+(n==="contract"?".json":".py");independent_gate_pins[key]=identity(raws["gate_"+n]);}
 const result={
  core:parse("core"),derivation:parse("derivation"),bridge:parse("bridge"),roster:parse("original_roster"),
  extra:{"fixture_lineage.py":raws.fixture_lineage,"README.md":raws.app_readme,"original_runner.py":raws.original_runner},
  independent_gate_pins,source_basis:parse("source_basis"),binding_bodies:parse("binding_bodies"),
  public_paths:parse("public_paths"),final_clear_paths:parse("final_clear_paths"),
  final_contract:entry("final_contract"),final_workflow:entry("final_workflow"),
  original_gate_workflow:entry("original_gate_workflow"),final_roster:entry("final_roster")
 };
 for(const n of ["common","source","run","cold","contract"]){const key=n+(n==="contract"?".json":".py");need(result.bridge.complete_gate_files[key]===raws["gate_"+n],"entire independent native producer file "+key);}
 return result;
}
