function composeSubRefusalCensusRepair(input,U){
"use strict";
const checks=[],need=(ok,label)=>{checks.push({label,pass:!!ok});if(!ok)throw Error(label);};
const P=input.paths,B=input.complete_before,A={},beforeIdentity={},afterIdentity={},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
for(const key of ["readback","lineage","contract","workflow"]){const path=P[key];need(typeof B[path]==="string","complete before "+key);A[path]=B[path];beforeIdentity[path]=U.identity(B[path]);need(same(beforeIdentity[path],input.before_identities[path]),"fixed before identity "+key);}
need(input.parent_publication==="abbf621eb5a8d0fa10e1902fbfc290340e93a879","published Sub parent");
need(U.identity(input.complete_fixture_raw).bytes===input.fixture_identity.bytes&&U.identity(input.complete_fixture_raw).sha256===input.fixture_identity.sha256,"complete unchanged Sub fixture");
const fixture=JSON.parse(input.complete_fixture_raw),refusals=fixture.cases.flatMap(c=>c.actions.filter(a=>Object.prototype.hasOwnProperty.call(a,"native_status")).map(a=>a.native_status));
need(fixture.cases.length===56&&same(refusals,[5,2,5,2,2,10,2]),"complete actual seven expected native refusal values");
const old="wanted_refusals == [5, 2, 5, 2, 2, 10]",replacement="wanted_refusals == [5, 2, 5, 2, 2, 10, 2]";
need(A[P.readback].split(old).length===2,"one original source guard");
const at=A[P.readback].indexOf(old),edit={label:"preserve original six refusals and include the original Sub shape refusal",offset:at,before:old,after:replacement};
A[P.readback]=A[P.readback].slice(0,at)+replacement+A[P.readback].slice(at+old.length);
need(A[P.readback].slice(0,at)+old+A[P.readback].slice(at+replacement.length)===B[P.readback],"whole readback exact reverse");
need(A[P.readback].includes("actual_native_sessions=3, actual_native_refusals=7,")&&A[P.readback].includes("actual_native_refusals=14, actual_public_observations=804,"),"existing per-side/seven and dual/fourteen census retained");
const lineage=JSON.parse(B[P.lineage]),key="tests/public_tensor_autograd_frontend_v1/readback.py";
need(JSON.stringify(lineage,null,2)+"\n"===B[P.lineage],"complete old lineage JSON roundtrip loses no token");
const rows=lineage.current3908_integration.complete_file_rebindings,row=rows[key],oldRow=JSON.parse(JSON.stringify(row));
need(Object.keys(rows).length===21&&row.path===P.readback&&row.complete_current===B[P.readback]&&same(row.current_identity,beforeIdentity[P.readback]),"exact one of original21 current lineage rows");
row.complete_current=A[P.readback];row.current_identity=U.identity(A[P.readback]);row.complete_edits.push(edit);
A[P.lineage]=JSON.stringify(lineage,null,2)+"\n";
let f=row.complete_parent;for(const e of row.complete_edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"complete lineage forward: "+e.label);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
need(f===A[P.readback],"whole extended lineage forward");
for(const e of [...row.complete_edits].reverse()){need(f.slice(e.offset,e.offset+e.after.length)===e.after,"complete lineage inverse: "+e.label);f=f.slice(0,e.offset)+e.before+f.slice(e.offset+e.after.length);}
need(f===row.complete_parent,"whole original historical source recovered");
const restoredLineage=JSON.parse(A[P.lineage]);restoredLineage.current3908_integration.complete_file_rebindings[key]=oldRow;
need(JSON.stringify(restoredLineage,null,2)+"\n"===B[P.lineage],"whole 8MB lineage inverse; every other field unchanged");
const contract=JSON.parse(B[P.contract]);need(JSON.stringify(contract,null,2)+"\n"===B[P.contract],"whole old contract JSON exact");
need(same(contract.production_files[P.readback],beforeIdentity[P.readback])&&same(contract.production_files[P.lineage],beforeIdentity[P.lineage])&&same(contract.source_derivations,beforeIdentity[P.lineage]),"three exact old contract source bindings");
const oldContractReadback=contract.production_files[P.readback],oldContractLineage=contract.source_derivations,oldProductionLineage=contract.production_files[P.lineage];
contract.production_files[P.readback]=U.identity(A[P.readback]);contract.production_files[P.lineage]=U.identity(A[P.lineage]);contract.source_derivations=U.identity(A[P.lineage]);A[P.contract]=JSON.stringify(contract,null,2)+"\n";
const restoredContract=JSON.parse(A[P.contract]);restoredContract.production_files[P.readback]=oldContractReadback;restoredContract.production_files[P.lineage]=oldProductionLineage;restoredContract.source_derivations=oldContractLineage;
need(JSON.stringify(restoredContract,null,2)+"\n"===B[P.contract],"whole contract inverse; no gate or population changes");
const workflowEdits=[];
for(const path of [P.readback,P.lineage,P.contract]){
 const a=JSON.stringify(path)+":"+JSON.stringify(U.identity(B[path])),b=JSON.stringify(path)+":"+JSON.stringify(U.identity(A[path]));
 need(A[P.workflow].split(a).length===2,"single complete workflow pin "+path);
 const offset=A[P.workflow].indexOf(a);workflowEdits.push({offset,before:a,after:b});A[P.workflow]=A[P.workflow].slice(0,offset)+b+A[P.workflow].slice(offset+a.length);
}
let wf=A[P.workflow];for(const e of [...workflowEdits].reverse()){need(wf.slice(e.offset,e.offset+e.after.length)===e.after,"workflow exact inverse coordinate");wf=wf.slice(0,e.offset)+e.before+wf.slice(e.offset+e.after.length);}
need(wf===B[P.workflow],"whole workflow inverse including every existing command");
for(const path of Object.values(P))afterIdentity[path]=U.identity(A[path]);
const report={schema:"heptatorch.public.tensor-main3908.sub-refusal-census-repair.v1",status:"PASS_EXACT_SOURCE_REPAIR_ONLY",parent_publication:input.parent_publication,complete_before_identities:beforeIdentity,complete_after_identities:afterIdentity,complete_readback_edit:edit,complete_lineage_row_key:key,complete_before_lineage_row:oldRow,complete_after_lineage_row:row,complete_workflow_edits:workflowEdits,complete_fixed_refusal_list:refusals,original_fixture_identity:input.fixture_identity,complete_source_checks:checks,scope:{production_files:4,semantic_assertions_replaced:1,original_six_prefix_retained:true,all_original_Owner_numeric_resource_predicates_preserved:true,source_lineage_checker_unchanged:true,package_and_reference_contracts_unchanged:true,warning_workflow_unchanged:true,source_only:true,Python_executed:false,native_executed:false,old_published_source_preserved:true,original_actual_result_not_inferred:true}};
return {complete_after:A,complete_report:report};
}