function auditBroadcastJsonBoundary(raws,B){
 "use strict";
 const checks=[];
 const need=(v,m)=>{if(!v)throw Error(m);checks.push(m);};
 const pin=s=>B.pin(s);
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const samePin=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 const count=(s,t)=>s.split(t).length-1;
 const old=JSON.parse(raws.old97),next=JSON.parse(raws.new97),inverse=JSON.parse(raws.inverse);
 need(samePin(pin(raws.old97),inverse.original)&&samePin(pin(raws.new97),inverse.effective),"both entire packet inverse endpoints");
 need(Object.keys(old.files).length===97&&Object.keys(next.files).length===97,"exact original and current97 whole files");
 need(eq(Object.keys(old.files).sort(),Object.keys(next.files).sort()),"complete file census unchanged");
 const memberPins={old:{},current:{}};
 for(const [label,P]of [["old",old],["current",next]]){
  for(const [name,row]of Object.entries(P.files)){
   need(typeof row.text==="string"&&!name.startsWith("/")&&!name.split("/").includes(".."),"ordinary relative source member "+label+":"+name);
   const got=pin(row.text);need(samePin(got,row),"entire source member "+label+":"+name);memberPins[label][name]=got;
  }
 }
 const changed=Object.keys(old.files).filter(n=>old.files[n].text!==next.files[n].text).sort();
 const wanted=["probe/reader.py","probe/source-index.json","probe/whole-immediate-inverses.json","probe/whole-source-inverses.json"].sort();
 need(eq(changed,wanted),"exact four changed current source members");
 need(inverse.unchanged_complete_files===93&&inverse.changed.length===4,"all93 other complete files retained");
 need(eq(inverse.changed.map(r=>r.name).sort(),wanted),"complete declared four-file inverse census");
 for(const row of inverse.changed)need(eq(row.original,old.files[row.name])&&eq(row.effective,next.files[row.name]),"entire old and new inverse member "+row.name);
 need(old.root===inverse.root.original&&next.root===inverse.root.effective&&old.root!==next.root,"explicit independent candidate roots");
 need(eq(old.source_manifest,inverse.source_manifest.original)&&eq(next.source_manifest,inverse.source_manifest.effective),"both complete source manifests");
 const restored=JSON.parse(JSON.stringify(next));restored.root=old.root;restored.source_manifest=old.source_manifest;
 for(const row of inverse.changed)restored.files[row.name]=row.original;
 need(JSON.stringify(restored,null,2)+"\n"===raws.old97,"entire1776028-byte original packet reconstructed");
 const replayed=JSON.parse(JSON.stringify(old));replayed.root=next.root;replayed.source_manifest=next.source_manifest;
 for(const row of inverse.changed)replayed.files[row.name]=row.effective;
 need(JSON.stringify(replayed,null,2)+"\n"===raws.new97,"entire1778782-byte current packet reconstructed");
 const before=' need(source_report==source_admission,"entire regenerated source admission matches actual original proof")';
 const inserted=[
  ' restored_four=source_admission["original_four_rows_restored"]',
  ' need(type(restored_four) is dict and set(restored_four)=={84,85,90,91} and all(type(k) is int for k in restored_four),"complete original four integer-key row provenance before JSON serialization")',
  ' source_admission_raw=(json.dumps(source_admission,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode()',
  ' need(pin(source_admission_raw)==C["reference_files"]["source-admission.json"] and source_admission_raw==binding.read(reference/"source-admission.json"),"entire regenerated proof JSON bytes equal the complete frozen original admission")',
  ' source_admission=json.loads(source_admission_raw)'
 ].join("\n")+"\n";
 const edit={before,after:inserted+before,count:1};
 need(eq(inverse.reader_single_insertion,edit),"exact reviewed five-line insertion including original complete equality");
 const oldReader=old.files["probe/reader.py"].text,newReader=next.files["probe/reader.py"].text;
 need(count(oldReader,before)===1&&count(oldReader,edit.after)===0&&count(newReader,edit.after)===1,"one insertion and original forward absence/cardinality guards");
 need(oldReader.replace(before,edit.after)===newReader&&newReader.replace(edit.after,before)===oldReader,"all original reader bytes recovered in both directions");
 const split=oldReader.indexOf(before);
 need(newReader.slice(0,split)===oldReader.slice(0,split)&&newReader.slice(split+inserted.length)===oldReader.slice(split),"every original statement before and after insertion is byte-identical");
 const ledgerProofs={};
 for(const ledger of ["whole-source-inverses.json","whole-immediate-inverses.json"]){
  const a=JSON.parse(old.files["probe/"+ledger].text),b=JSON.parse(next.files["probe/"+ledger].text);
  need(Object.keys(a.files).length===9&&Object.keys(b.files).length===9&&eq(Object.keys(a.files),Object.keys(b.files)),"complete nine source chains "+ledger);
  const ah=Object.fromEntries(Object.entries(a).filter(([k])=>k!=="files")),bh=Object.fromEntries(Object.entries(b).filter(([k])=>k!=="files"));
  need(eq(ah,bh),"every original source-ledger predicate "+ledger);
  for(const [name,row]of Object.entries(b.files)){
   const previous=a.files[name];
   if(name==="reader.py"){
    need(eq(row.edits,previous.edits.concat([edit]))&&eq(row.original,previous.original)&&row.basis===previous.basis,"one appended reader inverse with original whole basis "+ledger);
    need(eq(Object.fromEntries(Object.entries(row).filter(([k])=>!["edits","effective"].includes(k))),
            Object.fromEntries(Object.entries(previous).filter(([k])=>!["edits","effective"].includes(k)))),"all other reader inverse metadata unchanged "+ledger);
   }else need(eq(row,previous),"entire other source chain unchanged "+ledger+":"+name);
   const basis=next.files["probe/"+row.basis].text,target=next.files["probe/"+name].text;
   need(samePin(pin(basis),row.original)&&samePin(pin(target),row.effective),"whole chain endpoints "+ledger+":"+name);
   let text=basis;
   for(const e of row.edits){
    need(typeof e.before==="string"&&typeof e.after==="string"&&e.before!==""&&e.after!==""&&Number.isSafeInteger(e.count)&&e.count>0,"whole explicit source edit "+ledger+":"+name);
    need(count(text,e.before)===e.count,"complete forward count "+ledger+":"+name);
    text=text.split(e.before).join(e.after);
   }
   need(text===target,"entire forward source result "+ledger+":"+name);
   for(const e of [...row.edits].reverse()){
    need(count(text,e.after)===e.count,"complete inverse count "+ledger+":"+name);text=text.split(e.after).join(e.before);
   }
   need(text===basis,"entire original source restored "+ledger+":"+name);
   ledgerProofs[ledger+":"+name]={original:row.original,effective:row.effective,edits:row.edits.length,whole_forward_and_inverse:true};
  }
 }
 need(Object.keys(ledgerProofs).length===18,"all18 current complete source chains");
 const strictEngine=JSON.parse(next.files["probe/whole-source-inverses.json"].text).files["engine.py"];
 let et=next.files["probe/"+strictEngine.basis].text;
 for(const e of strictEngine.edits){need(count(et,e.before)===e.count&&!et.includes(e.after),"unchanged original engine derive.apply strict absence");et=et.split(e.before).join(e.after);}
 need(et===next.files["probe/engine.py"].text&&strictEngine.edits.length===13,"unchanged full13 engine adaptations remain under original strict source rule");
 const indexes={};
 for(const [label,P]of [["old",old],["current",next]]){
  const ir=P.files["probe/source-index.json"].text,I=JSON.parse(ir);
  need(samePin(pin(ir),P.source_manifest)&&Object.keys(I.files).length===87,"whole87 indexed inputs "+label);
  need(eq(Object.keys(I.files).map(n=>"probe/"+n).sort(),Object.keys(P.files).filter(n=>n.startsWith("probe/")&&n!=="probe/source-index.json").sort()),"complete exact probe census "+label);
  for(const[name,w]of Object.entries(I.files))need(samePin(pin(P.files["probe/"+name].text),w),"complete indexed source pin "+label+":"+name);
  indexes[label]=I;
 }
 need(eq(Object.fromEntries(Object.entries(indexes.old).filter(([k])=>k!=="files")),Object.fromEntries(Object.entries(indexes.current).filter(([k])=>k!=="files"))),"all other index fields unchanged");
 need(eq(Object.keys(indexes.old.files).filter(n=>!eq(indexes.old.files[n],indexes.current.files[n])).sort(),["reader.py","whole-immediate-inverses.json","whole-source-inverses.json"].sort()),"only three derived member pins changed inside source index");
 const ref=JSON.parse(raws.reference48),small=JSON.parse(raws.reference_small),C=JSON.parse(next.files["probe/runtime-config.json"].text);
 need(Object.keys(ref.files).length===48&&Object.keys(small.files).length===8,"complete reference48 and all eight original small reference files");
 for(const[name,row]of Object.entries(ref.files))need(samePin(pin(row.text),row.pin),"entire fixed reference source "+name);
 const refIndex=JSON.parse(ref.files["source-index.json"].text);
 need(eq(refIndex.files,C.reference_source_files)&&samePin(ref.source_manifest,C.reference_source_manifest)&&Object.keys(C.reference_source_files).length===47,"complete original reference source binding");
 need(ref.root===small.root&&ref.root===C.reference_root,"same actual complete fixed reference root");
 for(const[name,row]of Object.entries(small.files))need(samePin(pin(row.text),row.pin)&&samePin(row.pin,C.reference_files[name]),"whole actual original reference file "+name);
 need(Object.keys(C.reference_files).length===11,"all original11 actual reference-file pins retained");
 const savedRaw=small.files["source-admission.json"].text,saved=JSON.parse(savedRaw),savedPin=C.reference_files["source-admission.json"];
 need(savedPin.bytes===55881&&savedPin.sha256==="3e097ac77982517663d990fbc8168d2daa07e9e21cc67417dd9ef3e6e36a34ac","entire existing actual proof retained");
 const proof=ref.files["source-proof.py"].text;
 need(count(proof,"    four={84:2,85:14,90:8,91:20}")===1&&count(proof,"original_four_rows_restored=four,collector=collector")===1,"complete fixed source directly returns original four integer keys");
 need(eq(saved.original_four_rows_restored,{"84":2,"85":14,"90":8,"91":20}),"saved JSON contains exactly the same original four values as string keys");
 const decodeSDK=(raw,label)=>{
  const sdk=JSON.parse(raw);need(sdk.isError===false&&sdk.resultType==="complete"&&sdk.content.length===1&&sdk.content[0].type==="text","whole complete SDK result "+label);
  const data=JSON.parse(sdk.content[0].text);need(data.truncated===false&&data.encoding==="utf-8"&&Array.isArray(data.files),"whole ordinary file read result "+label);
  for(const row of data.files)need(row.eof===true&&samePin(pin(row.text),{bytes:row.size,sha256:row.sha256}),"whole captured original file "+label+":"+row.path);
  return data.files;
 };
 const diagnosisFiles=decodeSDK(raws.diagnostic_sdk,"original6778"),diagnosis=JSON.parse(diagnosisFiles.find(r=>r.path.endsWith("/report.json")).text);
 const differences=JSON.parse(diagnosisFiles.find(r=>r.path.endsWith("/complete-type-sensitive-differences.json")).text);
 const jsonDifferences=JSON.parse(diagnosisFiles.find(r=>r.path.endsWith("/complete-json-domain-differences.json")).text);
 need(diagnosis.original_python_equality===false&&diagnosis.type_sensitive_difference_count===1&&diagnosis.canonical_json_bytes_equal===true&&diagnosis.exact_json_domain_equality===true&&diagnosis.json_domain_difference_count===0,"actual original diagnostic has one exact type-boundary failure and equal complete JSON");
 need(diagnosis.all_inputs_unchanged===true&&diagnosis.complete_inputs===146&&diagnosis.native_started===false&&diagnosis.Torch_started===false&&diagnosis.observer_executed===false&&diagnosis.read_reference_called===false,"original diagnostic scope and complete input stability");
 need(eq(differences,[{actual_only:["84","85","90","91"],path:["original_four_rows_restored"],regenerated_only:[84,85,90,91]}])&&jsonDifferences.length===0,"complete actual difference is exactly the one known key domain");
 need(samePin(diagnosis.original_admission,savedPin)&&samePin(diagnosis.complete_regenerated_admission,savedPin),"diagnostic binds same complete55881-byte proof");
 const failures=decodeSDK(raws.failure_sdk,"original672f"),failure=JSON.parse(failures.find(r=>r.path.endsWith("/report.json")&&!r.path.includes("/processes/")).text);
 const error=failures.find(r=>r.path.endsWith("/runner.stderr")).text;
 need(failure.status==="FAIL"&&failure.processes.preflight.exit_code===1&&Object.keys(failure.processes).join()==="preflight"&&error.includes(before.trim()),"original preflight failure retained before any native stage");
 function quote(s){return JSON.stringify(s).replace(/[\u007f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));}
 let values=0,objects=0,arrays=0,numbers=0;
 function emit(v,depth=0){
  values++;const indent="  ".repeat(depth),child="  ".repeat(depth+1);
  if(v===null)return "null";
  if(typeof v==="boolean")return v?"true":"false";
  if(typeof v==="string")return quote(v);
  if(typeof v==="number"){if(!Number.isSafeInteger(v)||Object.is(v,-0))throw Error("audit model supports only observed exact safe source-proof integers");numbers++;return String(v);}
  if(Array.isArray(v)){arrays++;return v.length?"[\n"+v.map(x=>child+emit(x,depth+1)).join(",\n")+"\n"+indent+"]":"[]";}
  if(v&&typeof v==="object"){
   objects++;let entries;
   if(v instanceof Map){entries=[...v.entries()];if(!entries.every(([k])=>Number.isSafeInteger(k)))throw Error("mixed or unsupported integer-map key");entries.sort((a,b)=>a[0]-b[0]);}
   else{if(Object.getPrototypeOf(v)!==Object.prototype)throw Error("unsupported object");const keys=Object.keys(v).sort();if(!keys.every(k=>/^[\x00-\x7f]*$/.test(k)))throw Error("non-ASCII object keys outside this proof model");entries=keys.map(k=>[k,v[k]]);}
   return entries.length?"{\n"+entries.map(([k,x])=>child+quote(String(k))+": "+emit(x,depth+1)).join(",\n")+"\n"+indent+"}":"{}";
  }
  throw Error("unsupported source-proof value");
 }
 const canonical=emit(saved)+"\n";need(canonical===savedRaw,"independent complete exact source-proof JSON re-encoding");
 const valueCensus={values,objects,arrays,numbers};
 const clone=()=>JSON.parse(savedRaw),model=()=>{const x=clone();x.original_four_rows_restored=new Map([[84,2],[85,14],[90,8],[91,20]]);return x;};
 function boundary(value,wantedRaw,wantedPin){
  const four=value.original_four_rows_restored;
  if(!(four instanceof Map)||four.size!==4||![84,85,90,91].every(k=>four.has(k))||![...four.keys()].every(k=>typeof k==="number"&&Number.isSafeInteger(k)))throw Error("strict original four integer-key domain");
  const raw=emit(value)+"\n";
  if(!samePin(pin(raw),wantedPin)||raw!==wantedRaw)throw Error("complete serialized proof bytes and pin equality");
  const norm=JSON.parse(raw),actual=JSON.parse(wantedRaw);
  if(!eq(norm,actual))throw Error("preserved original entire JSON-domain equality");
  return raw;
 }
 need(boundary(model(),savedRaw,savedPin)===savedRaw,"independent finite data model accepts the exact original integer-key proof");
 const mutations=[
  ["string keys",v=>{v.original_four_rows_restored=new Map([["84",2],["85",14],["90",8],["91",20]]);}],
  ["missing key",v=>{v.original_four_rows_restored.delete(91);}],
  ["extra key",v=>{v.original_four_rows_restored.set(92,21);}],
  ["noninteger key",v=>{v.original_four_rows_restored.delete(84);v.original_four_rows_restored.set(true,2);}],
  ["changed original row",v=>{v.original_four_rows_restored.set(84,3);}],
  ["missing proof field",v=>{delete v.collector;}],
  ["changed population",v=>{v.cases=169;}],
  ["extra proof field",v=>{v.unapproved_extra_field=true;}],
  ["changed nested source pin",v=>{v.source_manifest.sha256="0".repeat(64);}],
  ["nonfinite value",v=>{v.cases=NaN;}],
  ["unsupported value",v=>{v.collector=undefined;}]
 ];
 const controls=[];
 for(const[name,fn]of mutations){const v=model();fn(v);let rejection=null;try{boundary(v,savedRaw,savedPin);}catch(e){rejection=String(e.message);}need(rejection!==null,"finite data corruption rejected "+name);controls.push({name,rejected:true,reason:rejection,Python_or_subject_code_executed:false});}
 for(const[name,wRaw,wPin]of [["changed original whitespace",savedRaw+"\n",pin(savedRaw+"\n")],["wrong complete hash",savedRaw,{bytes:savedPin.bytes,sha256:"0".repeat(64)}],["wrong complete byte count",savedRaw,{bytes:savedPin.bytes+1,sha256:savedPin.sha256}]]){
  let rejection=null;try{boundary(model(),wRaw,wPin);}catch(e){rejection=String(e.message);}need(rejection!==null,"finite binding corruption rejected "+name);controls.push({name,rejected:true,reason:rejection,Python_or_subject_code_executed:false});
 }
 const stable=["probe/engine.py","probe/model.py","probe/cases.py","probe/cases.json","probe/runtime-config.json","probe/preflight.py","probe/binding.py","probe/cold-reader.py","probe/source-bridge.py","probe/fixed215-validation-block.py","probe/original277-source-pins.json","controller.py"];
 for(const name of stable)need(old.files[name].text===next.files[name].text,"entire original runtime/reference consumer retained "+name);
 return {schema:"heptatorch.broadcast168.proof-json-boundary.independent-readonly-review.r158.v1",
 status:"PASS_EXACT_JSON_BOUNDARY_DELTA_WITH_ALL_ORIGINAL_BYTES_AND_PREDICATES_RETAINED",
 inputs:Object.fromEntries(Object.entries(raws).map(([name,s])=>[name,pin(s)])),
 whole_packet_inverses:{original:pin(raws.old97),effective:pin(raws.new97),both_entire_packets_reconstructed:true},
 changed_files:changed,unchanged_whole_files:93,complete_member_pins:memberPins,
 exact_inserted_lines:inserted.split("\n").filter(Boolean),original_equality_statement:before,
 all_original_reader_prefix_suffix_bytes_equal:true,current_insertion_forward_absence_checked:true,
 current_source_chains:ledgerProofs,whole_original_strict_engine_edits:13,
 complete_original_reference_sources:48,reference_source_manifest:C.reference_source_manifest,
 actual_original_proof:savedPin,whole_original_proof_JSON_equal:true,exact_original_four_map:saved.original_four_rows_restored,
 original_failure:{input:pin(raws.failure_sdk),exit:1,only_stage:"preflight",stderr:pin(error)},
 original_source_only_diagnostic:{input:pin(raws.diagnostic_sdk),complete_original_report:diagnosis,complete_difference:differences,complete_JSON_domain_differences:jsonDifferences},
 finite_data_model:{scope:"Exact observed source-proof data only, with explicit integer-key Map representation. Python/reader/producer/proof functions are not executed by this independent reviewer.",observed_value_census:valueCensus,positive_complete_bytes_equal:true,controls},
 source_and_data_check_count:checks.length,all_check_labels:checks,
 findings:[],interpretation:"JSON-domain reconstruction is checked against the entire original fixed byte string before the unchanged original equality. No fields are selected, dropped or recomputed. Original integer-key domain and values are separately bound.",
 limitations:["This review does not rerun the source proof or reference reader, and does not execute native/Torch/observers.","The finite boundary model is an independent data-only model, not a claim of Python interpreter execution.","Original fixed source hashes are essential; this is not a universal assertion of lossless serialization for arbitrary Python objects.","No runtime, Owner, memory or numerical qualification is transferred."],
 candidate_modified:false,H_calls:0,producer_executed:false,reader_or_observer_executed:false,Torch_executed:false,native_executed:false,numerically_qualified:false};
}