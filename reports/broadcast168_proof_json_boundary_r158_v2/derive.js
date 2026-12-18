(function(){
 const B=eval(load("byte_helper"))(),enc=eval(load("utf8encode_source"));
 const need=(v,m)=>{if(!v)throw Error(m)},pin=s=>({bytes:enc(s).length,sha256:B.sha256(enc(s))}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const old=load("broadcast_r158_native_final_packet"),oldRaw=load("broadcast_r158_native_final_packet_raw"),wanted=load("broadcast_r158_native_final_packet_frozen");
 need(same(pin(oldRaw),wanted.pin)&&Object.keys(old.files).length===97,"whole original97 frozen bytes");
 const P=JSON.parse(JSON.stringify(old));P.root="/data/heptatorch-ng6-broadcast168-native-r158-v2";
 const before=' need(source_report==source_admission,"entire regenerated source admission matches actual original proof")';
 const insertion=[
 ' restored_four=source_admission["original_four_rows_restored"]',
 ' need(type(restored_four) is dict and set(restored_four)=={84,85,90,91} and all(type(k) is int for k in restored_four),"complete original four integer-key row provenance before JSON serialization")',
 ' source_admission_raw=(json.dumps(source_admission,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode()',
 ' need(pin(source_admission_raw)==C["reference_files"]["source-admission.json"] and source_admission_raw==binding.read(reference/"source-admission.json"),"entire regenerated proof JSON bytes equal the complete frozen original admission")',
 ' source_admission=json.loads(source_admission_raw)'
 ].join("\n")+"\n";
 const after=insertion+before,originalReader=old.files["probe/reader.py"].text;
 need(originalReader.split(before).length-1===1,"one original equality predicate");
 const nextReader=originalReader.replace(before,after);
 need(nextReader.split(after).length-1===1&&nextReader.replace(after,before)===originalReader,"whole reader one-insertion inverse");
 P.files["probe/reader.py"]={text:nextReader,...pin(nextReader)};
 const edit={before,after,count:1};
 for(const ledger of ["whole-source-inverses.json","whole-immediate-inverses.json"]){
  const row=JSON.parse(P.files["probe/"+ledger].text),r=row.files["reader.py"];
  need(same(r.effective,pin(originalReader)),"whole reader predecessor endpoint "+ledger);
  r.edits.push(edit);r.effective=pin(nextReader);
  const text=JSON.stringify(row,null,2)+"\n";P.files["probe/"+ledger]={text,...pin(text)};
 }
 const chains={};
 for(const ledger of ["whole-source-inverses.json","whole-immediate-inverses.json"]){
  const rows=JSON.parse(P.files["probe/"+ledger].text).files;need(Object.keys(rows).length===9,"all original nine observer chains "+ledger);
  for(const [name,row]of Object.entries(rows)){
   const basis=P.files["probe/"+row.basis].text,target=P.files["probe/"+name].text;
   need(same(pin(basis),row.original)&&same(pin(target),row.effective),"entire endpoints "+name);
   let s=basis;for(const e of row.edits){need(s.split(e.before).length-1===e.count,"whole forward count "+name);s=s.split(e.before).join(e.after);}need(s===target,"whole forward "+name);
   for(const e of [...row.edits].reverse()){need(s.split(e.after).length-1===e.count,"whole inverse count "+name);s=s.split(e.after).join(e.before);}need(s===basis,"whole original inverse "+name);
   chains[ledger+":"+name]={original:row.original,effective:row.effective,edits:row.edits.length};
  }
 }
 const I=JSON.parse(P.files["probe/source-index.json"].text);
 I.files=Object.fromEntries(Object.entries(P.files).filter(([n])=>n.startsWith("probe/")&&n!=="probe/source-index.json").map(([n,r])=>[n.slice(6),{bytes:r.bytes,sha256:r.sha256}]));
 const indexRaw=JSON.stringify(I,null,2)+"\n";P.files["probe/source-index.json"]={text:indexRaw,...pin(indexRaw)};P.source_manifest=pin(indexRaw);
 need(Object.keys(I.files).length===87&&Object.keys(P.files).length===97,"whole original file census");
 const changed=Object.keys(P.files).filter(n=>P.files[n].text!==old.files[n].text);
 need(changed.slice().sort().join("\n")===["probe/reader.py","probe/source-index.json","probe/whole-immediate-inverses.json","probe/whole-source-inverses.json"].sort().join("\n"),"only exact four source/index members changed");
 for(const name of ["probe/engine.py","probe/model.py","probe/cases.py","probe/preflight.py","probe/binding.py","probe/cold-reader.py","probe/runtime-config.json","probe/source-bridge.py","controller.py"])need(P.files[name].text===old.files[name].text,"complete original unchanged "+name);
 const raw=JSON.stringify(P,null,2)+"\n";
 const inverse={schema:"heptatorch.broadcast168.proof-json-boundary.complete-capsule-inverse.r158.v2",original:pin(oldRaw),effective:pin(raw),root:{original:old.root,effective:P.root},source_manifest:{original:old.source_manifest,effective:P.source_manifest},changed:changed.map(name=>({name,original:old.files[name],effective:P.files[name]})),reader_single_insertion:edit,unchanged_complete_files:93,complete_historical_and_immediate_chains:chains,original_full_python_equality_predicate_unchanged:true,added_exact_serialized_full_byte_and_hash_equality:true,original_reference_source_and_all_values_unchanged:true,old672f_failure_preserved:true};
 const restored=JSON.parse(JSON.stringify(P));restored.root=old.root;restored.source_manifest=old.source_manifest;for(const row of inverse.changed)restored.files[row.name]=row.original;
 need(JSON.stringify(restored,null,2)+"\n"===oldRaw,"whole1776028-byte original capsule inverse");
 return {packet:P,raw,inverse,index:I};
})