function composeSqrtSourceLayerAdapters(input,U){
"use strict";
const {T}=input.paths,B=input.complete_before,A={},edits=[],checks=[],need=(v,l)=>{checks.push({label:l,pass:!!v});if(!v)throw Error(l);};
for(const p of input.source_order){need(typeof B[p]==="string","whole Square layer source "+p);A[p]=B[p];}
function edit(p,b,a,label){need(A[p].split(b).length===2,"one whole layer edit "+label);const offset=A[p].indexOf(b);edits.push({path:p,label,offset,before:b,after:a});A[p]=A[p].slice(0,offset)+a+A[p].slice(offset+b.length);}
function each(p,b,a,label){let at=0,n=0;while((at=A[p].indexOf(b,at))>=0){edits.push({path:p,label:label+" "+n++,offset:at,before:b,after:a});A[p]=A[p].slice(0,at)+a+A[p].slice(at+b.length);at+=a.length;}need(n>0,"all explicit repeated entry interfaces "+label);}
for(const file of ["square_source.py","div_source.py","sub_source.py","abs_source.py","neg_source.py"]){
 const p=T+"/"+file,direct=file==="square_source.py",previous=direct?"extension":"square";
 edit(p,direct?"modules, inputs, previous):":"square=None):",direct?"modules, inputs, previous, *, sqrt=None):":"square=None, sqrt=None):","explicit optional Sqrt argument "+file);
 const begin=A[p].indexOf("    current_profile, profile_fact = c.whole(\n"),end=A[p].indexOf('    inputs[profile_fact["path"]]',begin),old=A[p].slice(begin,end),prefix='    current_profile, profile_fact = c.whole(\n        package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",\n';
 need(begin>=0&&end>begin&&old.startsWith(prefix)&&old.endsWith(")\n"),"whole physical profile call "+file);
 const arg=old.slice(prefix.length,-2).trim();
 edit(p,old,prefix+'        sqrt["current_profile_identity"] if sqrt is not None else\n        ('+arg+'))\n',"highest Sqrt physical profile pin "+file);
 const anchor='    inputs[profile_fact["path"]] = profile_fact\n';
 const projection='    if sqrt is not None:\n        c.need('+(direct?'':'square is not None\n               and ')+'sqrt["schema"] == "heptatorch.public.sqrt-verified-beforeimages.v1"\n'+
'               and sqrt["source_extension_identity"] == contract["sqrt_extension"]["source_extension"]\n'+
'               and c.identity(api) == sqrt["current_API_identity"]\n'+
'               and c.identity(current_profile) == sqrt["current_profile_identity"]\n'+
'               and c.decode(current_profile) == spec\n'+
'               and sqrt["parent_API_identity"] == '+previous+'["current_API_identity"]\n'+
'               and sqrt["parent_profile_identity"] == '+previous+'["current_profile_identity"],\n'+
'               "whole actual Sqrt layer precedes the exact complete Square beforeimages")\n'+
'        api = sqrt["complete_parent_API"].encode("ascii", "strict")\n'+
'        current_api = api.decode("ascii", "strict")\n'+
'        current_profile = sqrt["complete_parent_profile"].encode("ascii", "strict")\n'+
'        spec = c.decode(current_profile)\n';
 edit(p,anchor,anchor+projection,"complete Sqrt to Square API/profile projection "+file);
 const fs=A[p].indexOf("    fixture_raw, fixture_fact = c.whole(\n"),fe=A[p].indexOf('    inputs[fixture_fact["path"]]',fs),oldFixture=A[p].slice(fs,fe),fp='    fixture_raw, fixture_fact = c.whole(\n        root / "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json",\n';
 need(fs>=0&&fe>fs&&oldFixture.startsWith(fp)&&oldFixture.endsWith(")\n"),"whole physical fixture call "+file);
 const fa=oldFixture.slice(fp.length,-2).trim();
 edit(p,oldFixture,fp+'        sqrt["current_fixture_identity"] if sqrt is not None else\n        ('+fa+'))\n',"highest Sqrt physical fixture pin "+file);
 const fixtureAnchor='    inputs[fixture_fact["path"]] = fixture_fact\n';
 edit(p,fixtureAnchor,fixtureAnchor+
'    if sqrt is not None:\n'+
'        c.need(c.identity(fixture_raw) == sqrt["current_fixture_identity"]\n'+
'               and sqrt["parent_fixture_identity"] == '+previous+'["current_fixture_identity"],\n'+
'               "whole actual80 fixture joined to exact72-case Square beforeimage")\n'+
'        fixture_raw = sqrt["complete_parent_fixture"].encode("ascii", "strict")\n'+
'        c.need(c.identity(fixture_raw) == '+previous+'["current_fixture_identity"],\n'+
'               "entire original Square fixture preserves every token and value")\n',"complete Sqrt fixture projection "+file);
}
{
 const p=T+"/source_lineage.py";
 edit(p,"square=None):","square=None, sqrt=None):","full original lineage explicit Sqrt argument");
 const anchor='    current_profile = c.whole(package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json")[0]\n';
 edit(p,anchor,anchor+
'    if sqrt is not None:\n'+
'        c.need(square is not None and division is not None and subtraction is not None\n'+
'               and absolute is not None and negation is not None\n'+
'               and sqrt["schema"] == "heptatorch.public.sqrt-verified-beforeimages.v1"\n'+
'               and sqrt["source_extension_identity"] == contract["sqrt_extension"]["source_extension"]\n'+
'               and c.identity(current_api) == sqrt["current_API_identity"]\n'+
'               and c.identity(current_profile) == sqrt["current_profile_identity"]\n'+
'               and c.decode(current_profile) == current_spec\n'+
'               and sqrt["parent_API_identity"] == square["current_API_identity"]\n'+
'               and sqrt["parent_profile_identity"] == square["current_profile_identity"],\n'+
'               "actual Sqrt bytes precede every complete Square/Div/Sub/Abs/Neg historical layer")\n'+
'        current_api = sqrt["complete_parent_API"].encode("ascii", "strict")\n'+
'        current_profile = sqrt["complete_parent_profile"].encode("ascii", "strict")\n'+
'        c.need(c.identity(current_api) == sqrt["parent_API_identity"]\n'+
'               and c.identity(current_profile) == sqrt["parent_profile_identity"],\n'+
'               "complete Square beforeimages retain original source and Owner identities")\n'+
'        current_spec = c.decode(current_profile)\n',"complete top Sqrt projection before all326 original getw predicates");
}
for(const file of ["check.py","getw_source_controls.py"]){
 const p=T+"/"+file,tag=file==="check.py"?"complete":"getw";
 const anchor='    square_guard = c.module(HERE / "square_source.py", "public_autograd3908_'+tag+'_square_source",\n        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/square_source.py"])\n';
 edit(p,anchor,
'    sqrt_guard = c.module(HERE / "sqrt_source.py", "public_autograd3908_'+tag+'_sqrt_source",\n'+
'        contract["production_files"]["tests/public_tensor_autograd_main3908_frontend_v1/sqrt_source.py"])\n'+
'    sqrt = sqrt_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)\n'+anchor,
"bind whole Sqrt source before all original layers "+file);
 edit(p,'square_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard)','square_guard.bind(c, ROOT, native, package, contract, abi, api, spec, modules, inputs, neg_guard, sqrt=sqrt)',"verified Sqrt to exact Square layer "+file);
 each(p,"square=square)","square=square, sqrt=sqrt)","every existing source/control entry "+file);
}
{
 const p=T+"/check.py",op='           and b"(3, 16, value._handle)" in api\n';
 edit(p,op,op+'           and b"(3, 11, value._handle)" in api\n',"exact native Sqrt request");
 for(const[b,a]of[['len(autograd["cases"]) == 72','len(autograd["cases"]) == 80'],['sum(len(row["actions"]) for row in autograd["cases"]) == 945','sum(len(row["actions"]) for row in autograd["cases"]) == 1036'],['len(autograd["host_rejections"]) == 35','len(autograd["host_rejections"]) == 38']])edit(p,b,a,"entire current source population "+b);
 const report='        complete_square_source_admission=square["admission"],\n';
 edit(p,report,report+'        complete_sqrt_source_admission=sqrt["admission"],\n',"complete separate Sqrt source admission");
}
for(const[p,s]of Object.entries(A)){let raw=s;for(const e of [...edits].filter(e=>e.path===p).reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"exact whole layer inverse "+e.label);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}need(raw===B[p],"whole Square source recovered "+p);}
need(A[T+"/source_lineage.py"].includes("sites == 326")&&(A[T+"/getw_source_controls.py"].match(/^    reject\("/gm)||[]).length===9&&A[T+"/getw_source_controls.py"].includes('name="original_selected_lookup_reproduces_KeyError"')&&A[T+"/getw_source_controls.py"].includes('name="complete_actual_fixed_lineage_accepts"'),"all326 sites and exact eleven getw controls preserved");
return {schema:"heptatorch.public.tensor-main3908.sqrt-complete-layer-composition.v1",status:"PASS_SOURCE_COMPOSITION_ONLY",complete_before:B,complete_after:A,complete_edits:edits,complete_source_checks:checks,scope:{whole_parent_layers_retained:true,original326_getw_and_all11_controls_preserved:true,Python_executed:false,native_executed:false,Torch_executed:false}};
}