function composeSquareSourceLayerAdapters(input,U){
"use strict";
const {T}=input.paths,B=input.complete_before,A={},edits=[],checks=[],need=(v,l)=>{checks.push({label:l,pass:!!v});if(!v)throw Error(l);};
for(const p of input.source_order){need(typeof B[p]==="string","whole Div layer source "+p);A[p]=B[p];}
function edit(p,b,a,label){need(A[p].split(b).length===2,"one whole layer edit "+label);const offset=A[p].indexOf(b);edits.push({path:p,label,offset,before:b,after:a});A[p]=A[p].slice(0,offset)+a+A[p].slice(offset+b.length);}
function each(p,b,a,label){let at=0,n=0;while((at=A[p].indexOf(b,at))>=0){edits.push({path:p,label:label+" "+n++,offset:at,before:b,after:a});A[p]=A[p].slice(0,at)+a+A[p].slice(at+b.length);at+=a.length;}need(n>0,"all explicit repeated interfaces "+label);}
for(const file of ["div_source.py","sub_source.py","abs_source.py","neg_source.py"]){
 const p=T+"/"+file,direct=file==="div_source.py",previous=direct?"extension":"division";
 edit(p,direct?"modules, inputs, previous):":"division=None):",direct?"modules, inputs, previous, *, square=None):":"division=None, square=None):","explicit optional Square argument "+file);
 const begin=A[p].indexOf("    current_profile, profile_fact = c.whole(\n"),end=A[p].indexOf('    inputs[profile_fact["path"]]',begin),old=A[p].slice(begin,end),prefix='    current_profile, profile_fact = c.whole(\n        package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",\n';
 need(begin>=0&&end>begin&&old.startsWith(prefix)&&old.endsWith(")\n"),"whole current physical profile call "+file);
 const arg=old.slice(prefix.length,-2).trim();
 edit(p,old,prefix+'        square["current_profile_identity"] if square is not None else\n        ('+arg+'))\n',"highest Square physical profile pin "+file);
 const anchor='    inputs[profile_fact["path"]] = profile_fact\n';
 const projection='    if square is not None:\n        c.need('+(direct?'':'division is not None\n               and ')+'square["schema"] == "heptatorch.public.square-verified-beforeimages.v1"\n'+
'               and square["source_extension_identity"] == contract["square_extension"]["source_extension"]\n'+
'               and c.identity(api) == square["current_API_identity"]\n'+
'               and c.identity(current_profile) == square["current_profile_identity"]\n'+
'               and c.decode(current_profile) == spec\n'+
'               and square["parent_API_identity"] == '+previous+'["current_API_identity"]\n'+
'               and square["parent_profile_identity"] == '+previous+'["current_profile_identity"],\n'+
'               "whole actual Square layer precedes the exact complete Div beforeimages")\n'+
'        api = square["complete_parent_API"].encode("ascii", "strict")\n'+
'        current_api = api.decode("ascii", "strict")\n'+
'        current_profile = square["complete_parent_profile"].encode("ascii", "strict")\n'+
'        spec = c.decode(current_profile)\n';
 edit(p,anchor,anchor+projection,"exact complete Square to Div API/profile projection "+file);
 const fs=A[p].indexOf("    fixture_raw, fixture_fact = c.whole(\n"),fe=A[p].indexOf('    inputs[fixture_fact["path"]]',fs),oldFixture=A[p].slice(fs,fe),fp='    fixture_raw, fixture_fact = c.whole(\n        root / "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json",\n';
 need(fs>=0&&fe>fs&&oldFixture.startsWith(fp)&&oldFixture.endsWith(")\n"),"whole physical fixture call "+file);
 const fa=oldFixture.slice(fp.length,-2).trim();
 edit(p,oldFixture,fp+'        square["current_fixture_identity"] if square is not None else\n        ('+fa+'))\n',"highest Square physical fixture pin "+file);
 const fixtureAnchor='    inputs[fixture_fact["path"]] = fixture_fact\n';
 edit(p,fixtureAnchor,fixtureAnchor+
'    if square is not None:\n'+
'        c.need(c.identity(fixture_raw) == square["current_fixture_identity"]\n'+
'               and square["parent_fixture_identity"] == '+previous+'["current_fixture_identity"],\n'+
'               "whole actual72 fixture joined to exact64-case Div beforeimage")\n'+
'        fixture_raw = square["complete_parent_fixture"].encode("ascii", "strict")\n'+
'        c.need(c.identity(fixture_raw) == '+previous+'["current_fixture_identity"],\n'+
'               "entire original Div fixture preserves every token and value")\n',"complete Square fixture projection "+file);
}
{
 const p=T+"/source_lineage.py";
 edit(p,"division=None):","division=None, square=None):","original full lineage explicit Square argument");
 const anchor='    current_profile = c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0]\n';
 edit(p,anchor,anchor+
'    if square is not None:\n'+
'        c.need(division is not None and subtraction is not None and absolute is not None and negation is not None\n'+
'               and square["schema"] == "heptatorch.public.square-verified-beforeimages.v1"\n'+
'               and square["source_extension_identity"] == contract["square_extension"]["source_extension"]\n'+
'               and c.identity(current_api) == square["current_API_identity"]\n'+
'               and c.identity(current_profile) == square["current_profile_identity"]\n'+
'               and c.decode(current_profile) == current_spec\n'+
'               and square["parent_API_identity"] == division["current_API_identity"]\n'+
'               and square["parent_profile_identity"] == division["current_profile_identity"],\n'+
'               "actual Square bytes precede every complete Div/Sub/Abs/Neg historical layer")\n'+
'        current_api = square["complete_parent_API"].encode("ascii", "strict")\n'+
'        current_profile = square["complete_parent_profile"].encode("ascii", "strict")\n'+
'        c.need(c.identity(current_api) == square["parent_API_identity"]\n'+
'               and c.identity(current_profile) == square["parent_profile_identity"],\n'+
'               "complete Div beforeimages retain original source and Owner identities")\n'+
'        current_spec = c.decode(current_profile)\n',"complete top Square projection before all original326 getw predicates");
}
for(const file of ["check.py","getw_source_controls.py"]){
 const p=T+"/"+file,tag=file==="check.py"?"complete":"getw";
 const anchor='    div_guard = c.module(HERE / "div_source.py", "public_autograd3908_'+tag+'_div_source",\n        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/div_source.py"])\n';
 edit(p,anchor,
'    square_guard = c.module(HERE / "square_source.py", "public_autograd3908_'+tag+'_square_source",\n'+
'        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/square_source.py"])\n'+
'    square = square_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)\n'+anchor,
"bind whole Square source before all original layers "+file);
 edit(p,'div_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)','div_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, square=square)',"verified Square to exact Div layer "+file);
 each(p,"division=division)","division=division, square=square)","every original source/control entry "+file);
}
{
 const p=T+"/check.py",op='           and b"(3, 26, value._handle)" in api\n';
 edit(p,op,op+'           and b"(3, 16, value._handle)" in api\n',"exact native Square request");
 for(const[b,a]of[['len(autograd["cases"]) == 64','len(autograd["cases"]) == 72'],['sum(len(row["actions"]) for row in autograd["cases"]) == 859','sum(len(row["actions"]) for row in autograd["cases"]) == 945'],['len(autograd["host_rejections"]) == 32','len(autograd["host_rejections"]) == 35']])edit(p,b,a,"entire source population "+b);
 const report='        complete_division_source_admission=division["admission"],\n';
 edit(p,report,report+'        complete_square_source_admission=square["admission"],\n',"complete separate Square source admission");
}
for(const[p,s]of Object.entries(A)){let raw=s;for(const e of [...edits].filter(e=>e.path===p).reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"exact full layer inverse "+e.label);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}need(raw===B[p],"whole Div source recovered "+p);}
need(A[T+"/source_lineage.py"].includes("sites == 326")&&(A[T+"/getw_source_controls.py"].match(/^    reject\("/gm)||[]).length===9&&A[T+"/getw_source_controls.py"].includes('name="original_selected_lookup_reproduces_KeyError"')&&A[T+"/getw_source_controls.py"].includes('name="complete_actual_fixed_lineage_accepts"'),"all326 sites and exact eleven getw controls preserved");
return {schema:"heptatorch.public.tensor-main3908.square-complete-layer-composition.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",complete_before:B,complete_after:A,complete_edits:edits,complete_source_checks:checks,scope:{whole_parent_layers_retained:true,original326_getw_and_all11_controls_preserved:true,Python_executed:false,native_executed:false,Torch_executed:false}};
}