function derivePublicDtypeELFRepresentationRepair(input,U){
"use strict";
let checks=0;const need=(ok,why)=>{checks++;if(!ok)throw Error(why);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pretty=x=>JSON.stringify(x,null,2)+"\n",clone=x=>JSON.parse(JSON.stringify(x));
need(input.schema==="heptatorch.public-dtype-ELF-representation-repair-input.v1","exact input schema");
need(input.dtype_parent==="51534c0901e48121d7b66133e168fcae704d5f80"&&input.tensor_parent==="3365cd1799233b8250e41efe3e587b72d9d3bc5b","fixed failed and Tensor parents");
need(input.frontend_checkout==="same_workflow_commit","explicit current source checkout mode");
const D="tests/public_dtype_frontend_v1/common.py",DC="tools/public_dtype_frontend_v1/source-contract.json",DW=".github/workflows/hia-public-dtype-frontend.yml",TC="tools/public_tensor_frontend_v1/contract.json",TW=".github/workflows/hia-public-tensor-frontend.yml";
const src={};for(const [path,value] of Object.entries(input.sources)){need(typeof value.raw==="string"&&same(U.identity(value.raw),value.identity),"whole input "+path);src[path]=value.raw;}
const tensor=input.complete_tensor_files;
need(Object.keys(tensor).length===17,"all seventeen frozen Tensor files");
const dc=JSON.parse(src[DC]),tc=JSON.parse(tensor[TC]);
need(pretty(dc)===src[DC]&&pretty(tc)===tensor[TC],"exact original contract serialization");
need(Object.keys(dc.production_files).length===13&&Object.keys(tc.complete_original_dtype_files).length===15,"complete current dtype source populations");
for(const [path,pin] of Object.entries(dc.production_files))need(typeof src[path]==="string"&&same(U.identity(src[path]),pin),"every original dtype production file "+path);
for(const [path,pin] of Object.entries(tc.production_files))need(typeof tensor[path]==="string"&&same(U.identity(tensor[path]),pin),"every original Tensor production file "+path);
for(const [path,pin] of Object.entries(tc.complete_original_dtype_files))need(typeof src[path]==="string"&&same(U.identity(src[path]),pin),"Tensor original dtype dependency "+path);
const complete_edits=[],outputs={};
function edit(path,raw,before,after,reason){need(before!==after&&raw.split(before).length===2,"one complete edit target "+path+" "+reason);const offset=raw.indexOf(before),next=raw.slice(0,offset)+after+raw.slice(offset+before.length);need(next.slice(offset,offset+after.length)===after,"forward coordinate "+reason);need(next.slice(0,offset)+before+next.slice(offset+after.length)===raw,"whole inverse "+reason);complete_edits.push({path,reason,offset,before,after,input:U.identity(raw),output:U.identity(next)});return next;}
const oldExpression='need(inspection == cold["library"]["inspection"], "whole original ELF inspection remains exact")';
const newExpression='need(canonical(inspection) == canonical(cold["library"]["inspection"]), "whole original ELF inspection remains exact")';
outputs[D]=edit(D,src[D],oldExpression,newExpression,"align only tuple/list JSON transport representation using the unchanged full canonical function");
need(outputs[D]===src[D].replace(oldExpression,newExpression),"one expression only");
const newdc=clone(dc);newdc.production_files[D]=U.identity(outputs[D]);
outputs[DC]=edit(DC,src[DC],pretty(dc),pretty(newdc),"only the complete common.py source identity");
function pinsLine(raw,pathMarker){const rows=raw.split("\n").filter(line=>line.startsWith("          pins = {")&&line.includes('"'+pathMarker+'"'));need(rows.length===1,"unique whole workflow pin map "+pathMarker);const line=rows[0];return{line,value:JSON.parse(line.slice("          pins = ".length))};}
const dp=pinsLine(src[DW],"heptatorch/__init__.py"),newdp=clone(dp.value);
need(Object.keys(dp.value).length===14,"fourteen complete dtype workflow pins");
for(const p of [D,DC]){need(same(dp.value[p],U.identity(src[p])),"original dtype workflow pin "+p);newdp[p]=U.identity(outputs[p]);}
outputs[DW]=edit(DW,src[DW],dp.line,"          pins = "+JSON.stringify(newdp),"two complete current dtype source identities");
const changedDtype=[D,DC,DW],newtc=clone(tc);
for(const p of changedDtype)newtc.complete_original_dtype_files[p]=U.identity(outputs[p]);
need(newtc.original_dtype_publication===input.dtype_parent,"retain exact historical dtype parent");
newtc.original_dtype15_changed=true;
const dep=newtc.dependency_checkouts.filter(row=>row.role==="original_dtype_frontend");
need(dep.length===1&&dep[0].commit===input.dtype_parent&&dep[0].path===".frontend","unique old frontend checkout");
dep[0].commit="${{ github.sha }}";
dep[0].commit_binding="the same exact workflow commit as .tensor-source; all fifteen complete source file identities are checked";
newtc.dtype_frontend_representation_repair={parent_publication:input.dtype_parent,original_failed_run:50490227220,original_failed_job:155791054245,original_failure_reclassified:false,changed_files:changedDtype.map(path=>({path,before:U.identity(src[path]),after:U.identity(outputs[path])})),comparison:'canonical(inspection) == canonical(cold["library"]["inspection"])',every_ELF_field_and_array_order_retained:true,HIA_implementation_or_C_adapter_changed:false,ordinary_dtype_observer_reader_and_fixture_bytes_changed:false,new_actual_qualification:false};
outputs[TC]=edit(TC,tensor[TC],pretty(tc),pretty(newtc),"three exact upstream source pins and explicit same-workflow checkout provenance");
const tp=pinsLine(tensor[TW],"heptatorch/__init__.py");need(same(tp.value,dp.value),"Tensor inherited complete dtype workflow pins");
let next=edit(TW,tensor[TW],tp.line,"          pins = "+JSON.stringify(newdp),"same two complete dtype source pins as repaired standalone workflow");
next=edit(TW,next,"          ref: "+input.dtype_parent+"\n          path: .frontend","          ref: ${{ github.sha }}\n          path: .frontend","checkout repaired frontend at the exact same workflow commit as Tensor source");
const op=pinsLine(next,"tools/public_tensor_frontend_v1/package/heptatorch/tensors.py");
need(Object.keys(op.value).length===16&&same(op.value[TC],U.identity(tensor[TC])),"all sixteen original Tensor workflow source pins");
const np=clone(op.value);np[TC]=U.identity(outputs[TC]);
outputs[TW]=edit(TW,next,op.line,"          pins = "+JSON.stringify(np),"complete updated Tensor contract identity only");
function steps(raw){const positions=[...raw.matchAll(/^      -(?: name: (.+)|\n        name: (.+))$/gm)];need(positions.length>0,"whole steps found");return positions.map((m,i)=>{const name=m[1]||m[2];return{name:name.startsWith('"')?JSON.parse(name):name,raw:raw.slice(m.index,i+1<positions.length?positions[i+1].index:raw.length)};});}
const ds0=steps(src[DW]),ds1=steps(outputs[DW]),ts0=steps(tensor[TW]),ts1=steps(outputs[TW]);
need(ds0.length===32&&ds1.length===32,"all thirty-two original dtype workflow steps");
need(ts0.length===52&&ts1.length===52,"all fifty-two original Tensor workflow steps");
const dtypeChanges=[],tensorChanges=[];
for(let i=0;i<ds0.length;i++){need(ds0[i].name===ds1[i].name,"dtype step name/order "+i);if(ds0[i].raw!==ds1[i].raw)dtypeChanges.push(i+1);}
for(let i=0;i<ts0.length;i++){need(ts0[i].name===ts1[i].name,"Tensor step name/order "+i);if(ts0[i].raw!==ts1[i].raw)tensorChanges.push(i+1);}
need(dtypeChanges.length===1&&ds0[dtypeChanges[0]-1].name==="Bind every current source and the exact original observation adapter","only dtype full pin step changes");
need(tensorChanges.length===3,"only frontend checkout plus two pin steps in Tensor workflow");
for(const i of tensorChanges)need(["Check out the complete current normal package and receiving sources","Bind every current source and the exact original observation adapter","Bind every Tensor source and current four-argument Owner interface"].includes(ts0[i-1].name),"only intended Tensor step "+ts0[i-1].name);
for(const key of ["source","native","Owner","production_files","installed_package","original_native_publication","original_native_workflow","original_native_contract","source_owned_catalogue","process_owner","process_owner_origin","environment","qualification_seconds","cleanup_seconds","unchanged_native_limits","unchanged_public_frame_limits","planned_finite_application","planned_original_builds","full_frontend_qualified","public_Tensor_API_executed","canonical_default_changed","global_coverage_counts_changed"])need(same(tc[key],newtc[key]),"unchanged complete Tensor contract field "+key);
for(const key of Object.keys(dc))if(key!=="production_files")need(same(dc[key],newdc[key]),"unchanged complete dtype contract field "+key);
for(const [path,pin] of Object.entries(dc.production_files))if(path!==D)need(same(pin,newdc.production_files[path])&&U.identity(src[path]).sha256===pin.sha256,"unchanged full dtype source "+path);
for(const [path,pin] of Object.entries(tc.complete_original_dtype_files))if(!changedDtype.includes(path))need(same(pin,newtc.complete_original_dtype_files[path]),"twelve unchanged dtype source pins "+path);
for(const [path,raw] of Object.entries(tensor))if(path!==TC&&path!==TW)need(same(U.identity(raw),tc.production_files[path]),"fifteen unchanged Tensor implementation/fixture source files "+path);
const recovered={...outputs};
for(let i=complete_edits.length-1;i>=0;i--){const e=complete_edits[i],raw=recovered[e.path];need(same(U.identity(raw),e.output)&&raw.slice(e.offset,e.offset+e.after.length)===e.after,"complete inverse input "+i);recovered[e.path]=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);need(same(U.identity(recovered[e.path]),e.input),"complete inverse output "+i);}
for(const p of Object.keys(outputs))need(recovered[p]===(p===TC||p===TW?tensor[p]:src[p]),"recovered complete original file "+p);
return{schema:"heptatorch.public-dtype-ELF-representation-repair-derivation.v1",status:"PASS_COMPLETE_FIVE_FILE_SOURCE_DERIVATION_ONLY",checks,complete_edits,complete_outputs:outputs,output_identities:Object.fromEntries(Object.entries(outputs).map(([p,r])=>[p,U.identity(r)])),workflow_proof:{dtype_steps:ds1.length,dtype_changed_step_ordinals:dtypeChanges,Tensor_steps:ts1.length,Tensor_changed_step_ordinals:tensorChanges,all_other_whole_step_bodies_equal:true,all_step_names_and_order_equal:true},complete_inverse_restored_all_original_bytes:true,source_only:true,Python_executed:false,HIA_executed:false,native_executed:false,actual_ELF_bytes_received:false,original_failure_reclassified:false};
}
