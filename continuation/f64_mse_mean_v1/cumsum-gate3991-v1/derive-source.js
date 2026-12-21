async function deriveCumsumTyped3991Gate(U,G,input,readRaw){
  const checks=[],reads=[],outputs={},edits=[],oldFiles={};
  const clone=x=>JSON.parse(JSON.stringify(x));
  const canonical=x=>JSON.stringify(x,Object.keys(x||{}).sort());
  function same(a,b){if(a===b)return true;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>same(x,b[i]));if(a&&b&&typeof a==="object"&&typeof b==="object"){const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return same(ak,bk)&&ak.every(k=>same(a[k],b[k]));}return false;}
  function need(ok,name){checks.push({name,passed:!!ok,domain:"SOURCE"});if(!ok)throw Error(name);}
  function identity(raw){return{blob_sha:G(raw,U),...U.identity(raw)};}
  function triplet(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
  function pair(p){return{bytes:p.bytes,sha256:p.sha256};}
  async function read(pin,role){need(pin&&/^[a-f0-9]{40}$/.test(pin.blob_sha)&&pin.bytes<=900000,"bounded exact SOURCE pin "+role);const raw=await readRaw(pin,role);need(typeof raw==="string"&&same(identity(raw),triplet(pin)),"whole EOF/Git/SHA SOURCE "+role);reads.push({role,pin:clone(pin)});return raw;}
  function put(path,raw){need(!outputs[path],"unique derived path "+path);outputs[path]={pin:{path,...identity(raw)},raw};}
  function replace(path,raw,before,after,label,count=1){let cursor=0,n=0;while(true){const at=raw.indexOf(before,cursor);if(at<0)break;n++;cursor=at+before.length;}need(n===count,"literal multiplicity "+label);let out=raw,shift=0,at=0;for(let i=0;i<count;i++){at=out.indexOf(before,at);edits.push({path,label,index:i,offset:at,before,after});out=out.slice(0,at)+after+out.slice(at+before.length);at+=after.length;}return out;}
  function patch(path,raw,before,after,label,count=1){return replace(path,raw,before,after,label,count);}
  function pathOf(path){return path.replace("public_tensor_cumsum_typed_training_v1","public_tensor_cumsum_typed_training3991_v1");}
  function mapPaths(x){if(typeof x==="string")return pathOf(x);if(Array.isArray(x))return x.map(mapPaths);if(x&&typeof x==="object"){const y={};for(const[k,v]of Object.entries(x))y[pathOf(k)]=mapPaths(v);return y;}return x;}
  const parentRaw=await read(input.parent_contract,"parent_gate_contract"),parent=JSON.parse(parentRaw);
  need(parent.schema==="heptatorch.cumsum-typed.gate-source-contract.v1","exact prior gate schema");
  need(same(parent.combined_population,{cases:126,original122_comparisons:244,additional4_comparisons:8,total_comparisons:252,fresh_supervised_processes:10,native_workers:6,fixed_reference_workers:3,SOURCE_workers:1}),"unchanged126/252/10 obligations");
  for(const[path,p]of Object.entries(parent.production_files))oldFiles[path]=await read({path,...p},"parent:"+path);
  const sourceRaw=await read(input.source_contract,"current_source_contract"),S=JSON.parse(sourceRaw);
  const nativeRaw=await read(input.native_contract,"current_native_contract"),N=JSON.parse(nativeRaw);
  const interfaceRaw=await read(input.source_interface,"current_source_interface"),I=JSON.parse(interfaceRaw);
  const componentRaw=await read(input.canonical_component,"canonical_component"),M=JSON.parse(componentRaw);
  const specRaw=await read(input.source_spec,"current_public_source_spec"),spec=JSON.parse(specRaw);
  need(same(pair(I.source),S.source)&&same(S.source,N.candidate_source)&&same(S.source,spec.source),"same3991 source chain");
  need(S.complete_counts.core_functions===3991&&N.source_population.candidate_core_functions===3991&&I.complete_counts.core_functions===3991,"exact3991 core");
  need(S.complete_counts.external_calls===32313&&S.qualification_only_counts.external_calls===32320&&S.limits.strict_external_calls===32768,"actual main/probe external counts and original cap");
  need(same(I.canonical_component,triplet(input.canonical_component)),"canonical component pin");
  need(spec.schema==="heptatorch.public.training3991.source-spec.v1"&&spec.profile===N.profile&&N.profile==="main3908-unified-f64-mse-mean-native-v1","current public source profile");
  need(same(N.source_contract,input.source_contract),"native-to-SOURCE contract exact identity");
  const found={},ranges=[],providerNames=["main_callforward_3908_v1_19","main_callforward_3908_v1_49","main_callforward_3908_v1_51","main_callforward_3908_v1_53"];
  for(const unitName of providerNames){
    const row=I.complete_units.find(x=>x.name===unitName);
    need(!!row&&I.complete_units.filter(x=>x.name===unitName).length===1,"unique full provider "+unitName);
    const current=S.complete_units.find(x=>x.name===unitName);
    need(!!current&&same(triplet(row),triplet(current))&&row.path===current.path,"current SOURCE unit path join "+unitName);
    const raw=await read(row,"provider:"+unitName);
    for(const m of raw.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([^\n]*\)\n/gm)){
      const name=m[1];if(!Object.prototype.hasOwnProperty.call(parent.required_HIA_bodies,name))continue;
      const end=raw.indexOf("\nend\n",m.index)+5;need(end>m.index&&!found[name],"unique complete required body "+name);
      const body=raw.slice(m.index,end),id=identity(body),changed=M.replacements.find(x=>x.name===name);
      if(changed){need(changed.complete_after===body&&same(identity(changed.complete_before),parent.required_HIA_bodies[name]),"four global exact before/after "+name);}
      else need(same(id,parent.required_HIA_bodies[name]),"five original cumsum bodies unchanged "+name);
      found[name]=id;ranges.push({name,source_unit:clone(row),offset:m.index,end,identity:id,previous_identity:parent.required_HIA_bodies[name],changed:!!changed,complete_body:body});
    }
  }
  need(Object.keys(found).length===9&&ranges.filter(x=>x.changed).length===4,"all9 current bodies with4 global successors");
  const required=Object.fromEntries(Object.keys(parent.required_HIA_bodies).map(k=>[k,found[k]]));
  const oldTest="tests/public_tensor_cumsum_typed_training_v1/",newTest="tests/public_tensor_cumsum_typed_training3991_v1/";
  for(const[path,before]of Object.entries(oldFiles)){
    if(path.endsWith("pending-image-binding.json"))continue;
    const afterPath=pathOf(path);let raw=before;
    if(path===oldTest+"common.py"){
      raw=patch(afterPath,raw,'tools/public_tensor_cumsum_typed_training_v1/contract.json','tools/public_tensor_cumsum_typed_training3991_v1/contract.json',"separate3991 contract path");
      raw=patch(afterPath,raw,'heptatorch.cumsum-typed.gate-source-contract.v1','heptatorch.cumsum-typed3991.gate-source-contract.v1',"separate3991 contract schema");
    }
    if(path===oldTest+"image.py"){
      raw=patch(afterPath,raw,'Explicit late binding to a newly qualified image; old3960 qualification is refused.','Exact3991 late binding; earlier image qualifications remain separate.',"image scope description");
      raw=patch(afterPath,raw,'heptatorch.cumsum-typed.exact-image-binding.v1','heptatorch.cumsum-typed3991.exact-image-binding.v1',"exact3991 binding schema");
      raw=patch(afterPath,raw,'HOLD_MISSING_NEW3963_SOURCE_NATIVE_PUBLIC_BINDING','HOLD_MISSING_NEW3991_SOURCE_NATIVE_PUBLIC_BINDING',"pending3991 status");
      raw=patch(afterPath,raw,'heptatorch.public.training3963.runtime-profile.v1','heptatorch.public.training3991.runtime-profile.v1',"installed3991 profile");
      raw=patch(afterPath,raw,'heptatorch.public.training3963.activation.v1','heptatorch.public.training3991.activation.v1',"installed3991 activation");
      raw=patch(afterPath,raw,'ADMITTED_UNIFIED3963_LOWLEVEL_TRAINING_UNEXECUTED','ADMITTED_UNIFIED3991_LOWLEVEL_TRAINING_UNEXECUTED',"installed3991 lowlevel status");
      raw=patch(afterPath,raw,'and spec["source"]==candidate and spec["native_image"] is None','and spec["schema"]=="heptatorch.public.training3991.source-spec.v1"\n        and spec["source"]==candidate and spec["native_image"] is None',"explicit3991 source-spec schema");
      const helper='def require_current_declarations(C,c,binding):\n    """Pure exact declarations only; no process or actual qualification."""\n    fixed=c["required_current_image"]\n    C.need(binding["schema"]==SCHEMA\n        and binding["source_contract"]==fixed["source_contract"]\n        and binding["native_contract"]==fixed["native_contract"]\n        and binding["required_HIA_bodies"]==c["required_HIA_bodies"],\n        "exact current3991 source/native declarations and all nine current bodies")\n    return fixed\n\n';
      raw=patch(afterPath,raw,'def load(C,env,path,sha,installation):',helper+'def load(C,env,path,sha,installation):',"actual pure declaration selector");
      raw=patch(afterPath,raw,'C.need(type(binding) is dict and set(binding)==FIELDS and not pure_pending(binding)','C.need(type(binding) is dict and set(binding)==FIELDS and binding["schema"]==SCHEMA\n        and not pure_pending(binding)',"require exact binding schema before reads");
      raw=patch(afterPath,raw,'    def source(pin):\n','    fixed=require_current_declarations(C,c,binding)\n    def source(pin):\n',"invoke current selector before source reads");
      raw=patch(afterPath,raw,'C.need(candidate!=OLD_SOURCE and N["candidate_source"]==P["candidate_source"]==candidate','C.need(candidate!=OLD_SOURCE and candidate==fixed["source"]\n        and N["candidate_source"]==P["candidate_source"]==candidate\n        and P["runtime_source_profile"]==fixed["runtime_source_profile"]\n        and {key:P["installed_package"][SOURCE_SPEC][key] for key in ("blob_sha","bytes","sha256")}\n            ==fixed["source_spec_identity"]',"exact source and full public Spec join");
      raw=patch(afterPath,raw,'S["complete_counts"]["core_functions"]==3963','S["complete_counts"]["core_functions"]==3991\n        and S["complete_counts"]==fixed["complete_counts"]\n        and S["qualification_only_counts"]==fixed["qualification_only_counts"]',"current complete main/probe census");
      raw=patch(afterPath,raw,'N["source_population"]["candidate_core_functions"]==3963','N["source_population"]["candidate_core_functions"]==3991',"current native core count");
    }
    if(path===oldTest+"source_controls.py"){
      raw=patch(afterPath,raw,'def run(C,P,T,I,Q,plan,pending):','def run(C,P,T,I,Q,plan,pending,config):',"pass exact current source configuration to controls");
      raw=patch(afterPath,raw,'    checks.extend(installation_controls(C,I))','    checks.extend(installation_controls(C,I))\n    checks.extend(current_declaration_controls(C,I,config))',"retain old controls then exact3991 controls");
      raw=patch(afterPath,raw,'SOURCE_TEMPLATE_OWN3963_IMAGE_REQUIRED','SOURCE_TEMPLATE_OWN3991_IMAGE_REQUIRED',"NON_NATIVE current template label",2);
      raw=patch(afterPath,raw,'heptatorch.public.training3963.source-spec.v1','heptatorch.public.training3991.source-spec.v1',"NON_NATIVE actual source helper schema");
      raw=patch(afterPath,raw,'main3908-unified-f64-cumsum-native-v1','main3908-unified-f64-mse-mean-native-v1',"NON_NATIVE current profile");
      raw=patch(afterPath,raw,'heptatorch.public.training3963.runtime-profile.v1','heptatorch.public.training3991.runtime-profile.v1',"NON_NATIVE actual profile helper schema");
      raw=patch(afterPath,raw,'heptatorch.public.training3963.activation.v1','heptatorch.public.training3991.activation.v1',"NON_NATIVE current activation");
      raw=patch(afterPath,raw,'ADMITTED_UNIFIED3963_LOWLEVEL_TRAINING_UNEXECUTED','ADMITTED_UNIFIED3991_LOWLEVEL_TRAINING_UNEXECUTED',"NON_NATIVE current lowlevel status");
      const appendix='\n\ndef current_declaration_controls(C,image,config):\n    """Explicit NON_NATIVE declarations exercise the production pure selector."""\n    fixed=config["required_current_image"]\n    value=dict(schema=image.SCHEMA,source_contract=copy.deepcopy(fixed["source_contract"]),\n        native_contract=copy.deepcopy(fixed["native_contract"]),\n        required_HIA_bodies=copy.deepcopy(config["required_HIA_bodies"]))\n    C.need(image.require_current_declarations(C,config,value) is fixed,\n           "same current3991 declarations selected without reads or actual admission")\n    checks=[dict(name="exact3991-declaration-selector",passed=True,domain="NON_NATIVE")]\n    mutations=[\n        ("old3963-binding-schema",lambda v:v.update(schema="heptatorch.cumsum-typed.exact-image-binding.v1")),\n        ("different-source-path",lambda v:v["source_contract"].update(path="NON_NATIVE/other/contract.json")),\n        ("different-source-blob",lambda v:v["source_contract"].update(blob_sha="0"*40)),\n        ("different-native-body",lambda v:v["native_contract"].update(sha256="0"*64)),\n        ("old3963-global-body",lambda v:v["required_HIA_bodies"].update(f64ad_node_valid='+JSON.stringify(parent.required_HIA_bodies.f64ad_node_valid)+')),\n        ("missing-cumsum-body",lambda v:v["required_HIA_bodies"].pop("cumsumad_f64_v1_pullback")),\n    ]\n    for name,mutate in mutations:\n        bad=copy.deepcopy(value);mutate(bad)\n        try:\n            image.require_current_declarations(C,config,bad)\n        except (ValueError,TypeError,KeyError):\n            checks.append(dict(name=name,passed=True,rejected=True,domain="NON_NATIVE"))\n        else:\n            raise ValueError("current3991 declaration rejection did not occur: "+name)\n    return checks\n';
      raw=patch(afterPath,raw,raw.slice(-32),raw.slice(-32)+appendix,"append seven future exact-declaration controls");
    }
    if(path===oldTest+"check_source.py"){
      raw=patch(afterPath,raw,'M["source_controls"].run(C,M["population"],M["actions"],M["image"],M["records"],plan,pending)','M["source_controls"].run(C,M["population"],M["actions"],M["image"],M["records"],plan,pending,c)',"actual future SOURCE control call signature");
    }
    put(afterPath,raw);
  }
  const pendingPath=parent.pending_image_binding.path,oldPending=JSON.parse(oldFiles[pendingPath]);
  const pending=clone(oldPending);
  pending.schema="heptatorch.cumsum-typed3991.exact-image-binding.v1";
  pending.status="HOLD_MISSING_NEW3991_SOURCE_NATIVE_PUBLIC_BINDING";
  pending.required_HIA_bodies=clone(required);
  put(pathOf(pendingPath),JSON.stringify(pending,null,2)+"\n");
  const C=mapPaths(parent);
  C.schema="heptatorch.cumsum-typed3991.gate-source-contract.v1";
  C.qualification_scope="The complete original126 population on exact3991 only after its independent source/native/public admission and all original252 observed comparisons; no previous image qualification transfers.";
  C.required_HIA_bodies=required;
  C.required_HIA_binding.core_functions=3991;
  C.required_HIA_binding.old3963_not_qualified=true;
  C.required_current_image={
    source_contract:clone(input.source_contract),native_contract:clone(input.native_contract),
    source:clone(S.source),source_spec_identity:triplet(input.source_spec),
    runtime_source_profile:spec.profile,complete_counts:clone(S.complete_counts),
    qualification_only_counts:clone(S.qualification_only_counts)
  };
  C.complete_component_provenance.current3991_source_interface=clone(input.source_interface);
  C.complete_component_provenance.current3991_canonical_component=clone(input.canonical_component);
  C.complete_component_provenance.predecessor_gate_contract=clone(input.parent_contract);
  C.complete_component_provenance.five_original_cumsum_bodies_unchanged=true;
  C.complete_component_provenance.four_global_successors=ranges.filter(x=>x.changed).map(x=>({name:x.name,before:x.previous_identity,after:x.identity}));
  C.historical_fixed_baseline.current3991_actual_native_qualification=null;
  for(const path of Object.keys(C.production_files)){need(!!outputs[path],"all current production files emitted "+path);C.production_files[path]=triplet(outputs[path].pin);}
  for(const row of Object.values(C.module_roles)){if(outputs[row.path])Object.assign(row,triplet(outputs[row.path].pin));}
  for(const key of ["population_plan","pending_image_binding","fixed_Torch_cumsum_source"]){Object.assign(C[key],triplet(outputs[C[key].path].pin));}
  C.future_entry.exact_image_binding_schema=pending.schema;
  C.future_entry.final_binding_supplied_by_public_consumer=true;
  const contractPath="tools/public_tensor_cumsum_typed_training3991_v1/contract.json";
  put(contractPath,JSON.stringify(C,null,2)+"\n");
  need(same(C.population,parent.population)&&same(C.combined_population,parent.combined_population)&&same(C.families,parent.families),"all original case and process populations unchanged");
  for(const key of ["comparison","original_limits","timeouts","basis_files"])need(same(C[key],parent[key]),"whole original "+key+" unchanged");
  const changedPaths=new Set(edits.map(e=>e.path));
  need(changedPaths.size===4,"exact four Python consumers changed");
  for(const[path,before]of Object.entries(oldFiles)){
    const afterPath=pathOf(path);if(path===pendingPath)continue;
    const e=edits.filter(x=>x.path===afterPath);let forward=before;
    for(const x of e){need(forward.slice(x.offset,x.offset+x.before.length)===x.before,"forward original literal "+x.label);forward=forward.slice(0,x.offset)+x.after+forward.slice(x.offset+x.before.length);}
    need(forward===outputs[afterPath].raw,"complete forward "+afterPath);let inverse=outputs[afterPath].raw;
    for(const x of e.slice().reverse()){need(inverse.slice(x.offset,x.offset+x.after.length)===x.after,"inverse actual literal "+x.label);inverse=inverse.slice(0,x.offset)+x.before+inverse.slice(x.offset+x.after.length);}
    need(inverse===before,"whole inverse "+afterPath);
  }
  function diff(a,b,path=[]){if(same(a,b))return[];if(a&&b&&!Array.isArray(a)&&!Array.isArray(b)&&typeof a==="object"&&typeof b==="object"){const out=[];for(const key of [...new Set([...Object.keys(a),...Object.keys(b)])]){const before=Object.prototype.hasOwnProperty.call(a,key),after=Object.prototype.hasOwnProperty.call(b,key);if(!before||!after)out.push({path:[...path,key],before_present:before,after_present:after,before:before?a[key]:null,after:after?b[key]:null});else out.push(...diff(a[key],b[key],[...path,key]));}return out;}return[{path,before_present:true,after_present:true,before:a,after:b}];}
  function apply(value,rows,reverse){const result=clone(value);for(const row of reverse?rows.slice().reverse():rows){const path=row.path;let target=result;for(const key of path.slice(0,-1))target=target[key];const key=path[path.length-1],from=reverse?"after":"before",to=reverse?"before":"after";need(Object.prototype.hasOwnProperty.call(target,key)===row[from+"_present"]&&(!row[from+"_present"]||same(target[key],row[from])),"JSON exact "+(reverse?"inverse":"forward")+" "+path.join("."));if(row[to+"_present"])target[key]=clone(row[to]);else delete target[key];}return result;}
  const jsonLedgers=[];
  for(const [path,beforeRaw,afterRaw]of [[contractPath,parentRaw,outputs[contractPath].raw],[pathOf(pendingPath),oldFiles[pendingPath],outputs[pathOf(pendingPath)].raw]]){
    const before=JSON.parse(beforeRaw),after=JSON.parse(afterRaw),d=diff(before,after);
    need(same(apply(before,d,false),after)&&same(apply(after,d,true),before),"complete JSON forward/inverse "+path);
    need(JSON.stringify(before,null,2)+"\n"===beforeRaw&&JSON.stringify(after,null,2)+"\n"===afterRaw,"exact full JSON formatting "+path);
    jsonLedgers.push({path,complete_before:beforeRaw,complete_after:afterRaw,edits:d});
  }
  const textLedgers=[...changedPaths].map(path=>({path,complete_before:oldFiles[path.replace("public_tensor_cumsum_typed_training3991_v1","public_tensor_cumsum_typed_training_v1")],complete_after:outputs[path].raw,edits:edits.filter(e=>e.path===path)}));
  need(Object.keys(outputs).length===16,"complete16 independent production files");
  need(C.current_image_binding===null&&C.actual_native_qualification===null&&C.actual_Torch_qualification===null&&pending.public_contract===null&&pending.source_publication_commit===null,"explicit late binding and actual HOLD");
  return {schema:"heptatorch.cumsum-typed3991.complete-source-derivation.v1",status:"PASS_SOURCE_ONLY_PENDING_FINAL_PUBLIC_BINDING",checks,check_count:checks.length,complete_reads:reads,outputs,complete_text_derivations:textLedgers,complete_JSON_derivations:jsonLedgers,complete_actual_nine_body_ranges:ranges,original_numerical_population_unchanged:true,original_numeric_and_resource_gates_unchanged:true,new_declaration_controls:{cases:7,executed:false,domain:"future CPython NON_NATIVE using actual pure selector"},qualification:{CPython_executed:false,native_executed:false,Torch_executed:false,full_graph_or_SSA_reexecuted:false,final_public_binding:null,refs_written:false}};
}
