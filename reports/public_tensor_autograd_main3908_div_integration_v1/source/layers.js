function composeDivisionSourceLayerAdapters(input,U){
"use strict";
const {T}=input.paths,B=input.complete_before,A={},edits=[],checks=[],need=(v,l)=>{checks.push({label:l,pass:!!v});if(!v)throw Error(l);};
for(const p of Object.keys(B))A[p]=B[p];
function edit(p,b,a,label){need(A[p].split(b).length===2,"single complete layer edit "+label);const offset=A[p].indexOf(b);edits.push({path:p,label,offset,before:b,after:a});A[p]=A[p].slice(0,offset)+a+A[p].slice(offset+b.length);}
function replaceEach(p,b,a,label){let start=0,count=0;while((start=A[p].indexOf(b,start))>=0){edits.push({path:p,label:label+" "+count,offset:start,before:b,after:a});A[p]=A[p].slice(0,start)+a+A[p].slice(start+b.length);start+=a.length;count++;}need(count>0,"known repeated interface "+label);return count;}
for(const file of ["sub_source.py","abs_source.py","neg_source.py"]){
 const p=T+"/"+file;
 if(file==="sub_source.py")edit(p,"modules, inputs, previous):","modules, inputs, previous, *, division=None):","Sub optional verified Div layer");
 else edit(p,"subtraction=None):","subtraction=None, division=None):","optional verified Div layer "+file);
 const expected=file==="sub_source.py"?"extension":"subtraction";
 const profileStart=A[p].indexOf("    current_profile, profile_fact = c.whole(\n"),profileEnd=A[p].indexOf('    inputs[profile_fact["path"]]',profileStart),oldCall=A[p].slice(profileStart,profileEnd),prefix='    current_profile, profile_fact = c.whole(\n        package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",\n';
 need(oldCall.startsWith(prefix)&&oldCall.endsWith(")\n"),"whole existing physical profile call "+file);
 const oldArg=oldCall.slice(prefix.length,-2).trim();
 edit(p,oldCall,prefix+'        division["current_profile_identity"] if division is not None else\n        ('+oldArg+'))\n',"highest exact physical profile identity "+file);
 const profileAnchor='    inputs[profile_fact["path"]] = profile_fact\n';
 const profileProjection='    if division is not None:\n        c.need('+(expected==="subtraction"?'subtraction is not None\n               and ':'')+'division["schema"] == "heptatorch.public.div-verified-beforeimages.v1"\n               and division["source_extension_identity"] == contract["division_extension"]["source_extension"]\n               and c.identity(api) == division["current_API_identity"]\n               and c.identity(current_profile) == division["current_profile_identity"]\n               and c.decode(current_profile) == spec\n               and division["parent_API_identity"] == '+expected+'["current_API_identity"]\n               and division["parent_profile_identity"] == '+expected+'["current_profile_identity"],\n               "whole actual Div layer precedes the complete verified Sub beforeimages")\n        api = division["complete_parent_API"].encode("ascii", "strict")\n        current_api = api.decode("ascii", "strict")\n        current_profile = division["complete_parent_profile"].encode("ascii", "strict")\n        spec = c.decode(current_profile)\n';
 edit(p,profileAnchor,profileAnchor+profileProjection,"complete API/profile verified beforeimage projection "+file);
 const fixtureStart=A[p].indexOf("    fixture_raw, fixture_fact = c.whole(\n"),fixtureEnd=A[p].indexOf('    inputs[fixture_fact["path"]]',fixtureStart),oldFixture=A[p].slice(fixtureStart,fixtureEnd),fixturePrefix='    fixture_raw, fixture_fact = c.whole(\n        root / "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json",\n';
 need(oldFixture.startsWith(fixturePrefix)&&oldFixture.endsWith(")\n"),"whole existing physical fixture call "+file);
 const oldFixtureArg=oldFixture.slice(fixturePrefix.length,-2).trim();
 edit(p,oldFixture,fixturePrefix+'        division["current_fixture_identity"] if division is not None else\n        ('+oldFixtureArg+'))\n',"highest exact physical fixture identity "+file);
 const fixtureAnchor='    inputs[fixture_fact["path"]] = fixture_fact\n',fixtureProjection='    if division is not None:\n        c.need(c.identity(fixture_raw) == division["current_fixture_identity"]\n               and division["parent_fixture_identity"] == '+expected+'["current_fixture_identity"],\n               "whole actual64 fixture joined to exact56-case Sub beforeimage")\n        fixture_raw = division["complete_parent_fixture"].encode("ascii", "strict")\n        c.need(c.identity(fixture_raw) == '+expected+'["current_fixture_identity"],\n               "entire verified original Sub fixture retains every token and value")\n';
 edit(p,fixtureAnchor,fixtureAnchor+fixtureProjection,"complete verified original56 fixture projection "+file);
}
{
 const p=T+"/source_lineage.py";
 edit(p,"subtraction=None):","subtraction=None, division=None):","complete source lineage optional Div layer");
 const anchor='    current_profile = c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0]\n';
 const projection='    if division is not None:\n        c.need(subtraction is not None and absolute is not None and negation is not None\n               and division["schema"] == "heptatorch.public.div-verified-beforeimages.v1"\n               and division["source_extension_identity"] == contract["division_extension"]["source_extension"]\n               and c.identity(current_api) == division["current_API_identity"]\n               and c.identity(current_profile) == division["current_profile_identity"]\n               and c.decode(current_profile) == current_spec\n               and division["parent_API_identity"] == subtraction["current_API_identity"]\n               and division["parent_profile_identity"] == subtraction["current_profile_identity"],\n               "actual Div bytes precede Sub/Abs/Neg and all complete historical layers")\n        current_api = division["complete_parent_API"].encode("ascii", "strict")\n        current_profile = division["complete_parent_profile"].encode("ascii", "strict")\n        c.need(c.identity(current_api) == division["parent_API_identity"]\n               and c.identity(current_profile) == division["parent_profile_identity"],\n               "whole exact Sub beforeimages including original source and Owner bindings")\n        current_spec = c.decode(current_profile)\n';
 edit(p,anchor,anchor+projection,"exact top layer before original326/getw complete source gates");
}
for(const file of ["check.py","getw_source_controls.py"]){
 const p=T+"/"+file,tag=file==="check.py"?"complete":"getw";
 const anchor='    sub_guard = c.module(HERE / "sub_source.py", "public_autograd3908_'+tag+'_sub_source",\n        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/sub_source.py"])\n';
 const added='    div_guard = c.module(HERE / "div_source.py", "public_autograd3908_'+tag+'_div_source",\n        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/div_source.py"])\n    division = div_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)\n';
 edit(p,anchor,added+anchor,"load whole new source guard before original layers "+file);
 edit(p,'sub_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)','sub_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, division=division)',"verified Div input to Sub "+file);
 replaceEach(p,"subtraction=subtraction)","subtraction=subtraction, division=division)","retain all complete layer and control entrypoints "+file);
}
{
 const p=T+"/check.py";
 const op='           and b"(2, 3, left._handle, right._handle)" in api\n';edit(p,op,op+'           and b"(2, 4, left._handle, right._handle)" in api\n',"exact division native request present");
 for(const[b,a]of [['len(autograd["cases"]) == 56','len(autograd["cases"]) == 64'],['sum(len(row["actions"]) for row in autograd["cases"]) == 734','sum(len(row["actions"]) for row in autograd["cases"]) == 859'],['len(autograd["host_rejections"]) == 26','len(autograd["host_rejections"]) == 32'],['if "native_status" in action] == [5, 2, 5, 2, 2, 10, 2]','if "native_status" in action] == [5, 2, 5, 2, 2, 10, 2, 2]']])edit(p,b,a,"source census "+b);
 const r='        complete_subtraction_source_admission=subtraction["admission"],\n';edit(p,r,r+'        complete_division_source_admission=division["admission"],\n',"complete new source admission separately retained");
}
for(const[p,s]of Object.entries(A)){let restored=s;for(const e of [...edits].filter(e=>e.path===p).reverse()){need(restored.slice(e.offset,e.offset+e.after.length)===e.after,"complete layer reverse "+e.label);restored=restored.slice(0,e.offset)+e.before+restored.slice(e.offset+e.after.length);}need(restored===B[p],"whole exact prior source "+p);}
need(A[T+"/source_lineage.py"].includes('sites == 326')&&(A[T+"/getw_source_controls.py"].match(/^    reject\("/gm)||[]).length===9&&A[T+"/getw_source_controls.py"].includes('name="original_selected_lookup_reproduces_KeyError"')&&A[T+"/getw_source_controls.py"].includes('name="complete_actual_fixed_lineage_accepts"'),"original326 and eleven getw controls still explicit");
return {schema:"heptatorch.public.tensor-main3908.division-complete-layer-composition.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",complete_before:B,complete_after:A,complete_edits:edits,complete_source_checks:checks,scope:{whole_parent_layers_retained:true,original326_getw_and_all11_controls_preserved:true,Python_executed:false,native_executed:false,Torch_executed:false}};
}