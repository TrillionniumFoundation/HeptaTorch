function reviewTensorBasicOperations(input,generated,U,moduleSources){
 const checks=[],math=[];function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Error(label);}
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=U.identity;
 const F={...input.complete_parent_files,...generated.complete_files},T="tools/public_tensor_autograd_frontend_v1/",N="tests/public_tensor_autograd_frontend_v1/",R="tests/public_tensor_autograd_reference_v1/";
 const apiPath=T+"package/heptatorch/tensors.py",profilePath=T+"package/heptatorch/profiles/tensor_f32_autograd_main3777_v1.json";
 const fixture=JSON.parse(F[N+"autograd-fixtures.json"]),oldFixture=JSON.parse(input.complete_original_fixture);
 need(F[N+"autograd-fixtures.json"]===F[R+"fixtures.json"],"whole identical native and pinned reference fixture");
 const reproduced=new Function("return ("+input.complete_fixture_generator+");")()(input.complete_original_fixture);
 need(reproduced.raw===input.complete_extended_fixture&&reproduced.raw===F[N+"autograd-fixtures.json"],"complete fixture generator output exact");
 need(same(fixture.cases.slice(0,16),oldFixture.cases),"all original sixteen case objects exact");
 need(same(fixture.host_rejections.slice(0,6),oldFixture.host_rejections),"all original six host boundaries exact");
 for(const k of Object.keys(oldFixture))if(!["cases","host_rejections"].includes(k))need(same(fixture[k],oldFixture[k]),"unchanged original fixture field "+k);
 need(same(reproduced.counts,{cases:26,actions:265,captures:142,refusals:4,host_rejections:10,new_cases:10,new_actions:112}),"entire source fixture population");
 for(const [p,raw] of Object.entries(generated.complete_files)){
  const row=generated.complete_file_edits[p];let forward=input.complete_parent_files[p],reverse=raw;
  need(same(id(forward),row.parent)&&same(id(raw),row.current),"whole source identities "+p);
  for(const e of row.complete_edits){need(forward.slice(e.offset,e.offset+e.before.length)===e.before,"source forward region "+p);forward=forward.slice(0,e.offset)+e.after+forward.slice(e.offset+e.before.length);}
  for(const e of [...row.complete_edits].reverse()){need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"source inverse region "+p);reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);}
  need(forward===raw&&reverse===input.complete_parent_files[p],"complete inverse parent "+p);
 }
 function methods(raw,cls){const start=raw.indexOf("class "+cls+":"),next=raw.indexOf("\nclass ",start+1),part=raw.slice(start,next<0?raw.length:next);const m=[...part.matchAll(/^    def ([A-Za-z0-9_]+)\(/gm)],occ={};return m.map((v,i)=>({key:v[1]+"#"+(occ[v[1]]=(occ[v[1]]||0)+1),name:v[1],body:part.slice(v.index,i+1<m.length?m[i+1].index:part.length).replace(/\n    @[^\n]+\n?$/,"").trimEnd()}));}
 for(const [cls,added] of [["Tensor",["mul","relu","__mul__"]],["Runtime",["_mul","_relu"]]]){
  const before=methods(input.complete_parent_files[apiPath],cls),after=methods(F[apiPath],cls),kept=after.filter(m=>!added.includes(m.name));
  need(same(kept.map(x=>x.key),before.map(x=>x.key)),"all old method names/order "+cls);
  for(let i=0;i<before.length;i++)need(before[i].body===kept[i].body,"exact original method "+cls+"."+before[i].key);
  need(same(after.filter(m=>added.includes(m.name)).map(m=>m.name),added),"only declared added methods "+cls);
 }
 const runtime=F[apiPath];
 for(const s of ["self._exchange_locked([(2, 3, left._handle, right._handle)])","self._exchange_locked([(3, 5, value._handle)])","self._exchange_locked([(57, value._handle, seed, int(retain_graph))])","self._exchange_locked([(91, value._handle)])","self._exchange_locked([(92, value._handle, 0)])"])
  need(runtime.includes(s),"actual native delegate "+s);
 need(!runtime.includes("import torch")&&!runtime.includes("import numpy")&&!runtime.includes("def matmul("),"no foreign numerical fallback or selected matmul added");
 const spec=JSON.parse(F[profilePath]),abi=JSON.parse(F[T+"current-ABI.json"]),oldABI=JSON.parse(input.complete_parent_files[T+"current-ABI.json"]);
 need(runtime.includes("_SPEC = "+JSON.stringify(id(F[profilePath]))),"complete Runtime profile pin");
 need(same(abi.complete_selected_functions.slice(0,92),oldABI.complete_selected_functions),"all original ninety-two complete ABI bodies unchanged");
 need(abi.complete_support_module===oldABI.complete_support_module&&same(abi.Owner,oldABI.Owner)&&same(abi.source,oldABI.source),"unchanged complete HIA Owner and source");
 for(const row of input.complete_additional_HIA_rows){
  const m=moduleSources[row.module];need(typeof m==="string","whole actual current module "+row.module);
  const origin=input.complete_HIA_module_inputs.find(r=>r.path===row.module);need(origin&&same(id(m),{bytes:origin.bytes,sha256:origin.sha256}),"whole actual current module identity "+row.module);
  need(m.slice(row.offset,row.offset+row.body.length)===row.body&&same(id(row.body),{bytes:row.bytes,sha256:row.sha256}),"complete current HIA body exact "+row.name);
  need(same(abi.complete_selected_functions.find(r=>r.name===row.name),row),"current ABI append exact "+row.name);
  const calls=[...row.body.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]),uniq=[...new Set(calls)];
  need(same(uniq,row.callees)&&same(uniq.map(n=>[n,calls.filter(c=>c===n).length]),row.complete_callee_multiplicities),"all actual call names/multiplicities "+row.name);
 }
 const body=n=>abi.complete_selected_functions.find(x=>x.name===n).body;
 for(const n of ["ranknmmad3128_selected","main3692dag_ranknf32dag_selected"])need(body(n).includes('v8:u64 = const() {"value":25}')&&body(n).includes("v9:bool = compare.eq(v7,v8)"),"kind25 is required by selected getter route "+n);
 need(body("scalar_binary").includes('"function":"mulf"')&&body("f64_previous_binary").includes('"function":"bshape"')&&body("scalar_previous_back_binary").includes('"function":"binary_backward_read"'),"complete native multiplication/broadcast/derivative bodies bound");
 need(body("half_neg_previous_unary").includes('"function":"unary_value"')&&body("back_unary").includes('"function":"gadd"'),"complete native ReLU forward and backward bodies bound");
 const d=JSON.parse(F[T+"source-derivations.json"]);
 need(d.basic_operations_extension.complete_parent_fixture===input.complete_original_fixture&&d.basic_operations_extension.complete_parent_runtime===input.complete_parent_files[apiPath],"whole parent fixtures and runtime retained");
 for(const [p,row]of Object.entries(d.complete_file_derivations)){
  let f=row.complete_parent,r=row.complete_current;for(const e of row.complete_edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"inherited derivation forward "+p);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
  for(const e of [...row.complete_edits].reverse()){need(r.slice(e.offset,e.offset+e.after.length)===e.after,"inherited derivation inverse "+p);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}
  need(f===F[p]&&r===row.complete_parent&&same(id(f),row.current_identity)&&same(id(r),row.parent_identity),"entire original derivation chain "+p);
 }
 for(const [name,row]of Object.entries(d.complete_journal_composition.complete_runtime_branches)){
  let f=row.complete_parent,r=F[apiPath];for(const e of row.complete_edits){need(f.slice(e.offset,e.offset+e.before.length)===e.before,"journal branch forward "+name);f=f.slice(0,e.offset)+e.after+f.slice(e.offset+e.before.length);}
  for(const e of [...row.complete_edits].reverse()){need(r.slice(e.offset,e.offset+e.after.length)===e.after,"journal branch inverse "+name);r=r.slice(0,e.offset)+e.before+r.slice(e.offset+e.after.length);}
  need(f===F[apiPath]&&r===row.complete_parent,"whole journal parent "+name);
 }
 for(const [name,rows]of Object.entries(d.complete_journal_composition.complete_profile_branches)){
  let f=rows[0].before,r=F[profilePath];for(const e of rows){const a=e.character_offset;need(f.slice(a,a+e.before.length)===e.before,"profile branch forward "+name);f=f.slice(0,a)+e.after+f.slice(a+e.before.length);}
  for(const e of [...rows].reverse()){const a=e.character_offset;need(r.slice(a,a+e.after.length)===e.after,"profile branch inverse "+name);r=r.slice(0,a)+e.before+r.slice(a+e.after.length);}
  need(f===F[profilePath]&&r===rows[0].before,"whole profile branch "+name);
 }
 const c=JSON.parse(F[T+"contract.json"]),r=JSON.parse(F[R+"source-contract.json"]),oldc=JSON.parse(input.complete_parent_files[T+"contract.json"]),oldr=JSON.parse(input.complete_parent_files[R+"source-contract.json"]);
 for(const k of ["source","native","Owner","complete_original_dtype_files","process_owner","environment","qualification_seconds","cleanup_seconds","unchanged_native_limits","unchanged_public_frame_limits","planned_original_builds","planned_original_baseline","planned_complete_execution","dependency_checkouts","request_journal"])need(same(c[k],oldc[k]),"unchanged original contract "+k);
 for(const k of ["complete_original_sources","pinned_Torch","reference_execution","public_fields","native_public_ownership_not_Python_reference_counts","allow_unverified_local"])need(same(r[k],oldr[k]),"unchanged original reference contract "+k);
 for(const [p,pin] of Object.entries(c.production_files))if(F[p])need(same(id(F[p]),pin),"production complete pin "+p);else need(same(pin,oldc.production_files[p]),"untouched original production pin "+p);
 for(const [p,pin]of Object.entries(r.complete_reference_files))need(same(id(F[p]),pin),"complete reference pin "+p);
 for(const [p,pin]of Object.entries(c.installed_package)){const path=T+"package/"+p;if(F[path])need(same(id(F[path]),pin),"complete installed pin "+p);else need(same(pin,oldc.installed_package[p]),"untouched helper pin "+p);}
 need(same(c.reference_contract,id(F[R+"source-contract.json"]))&&same(c.source_derivations,id(F[T+"source-derivations.json"])),"contract complete reference/derivation identities");
 need(same(c.autograd_fixture,id(F[N+"autograd-fixtures.json"]))&&same(r.fixture,c.autograd_fixture),"three complete fixture pins");
 const refCommonHash=id(F[R+"common.py"]).sha256;
 for(const p of [R+"reference.py",R+"read.py",R+"run.py"])need(F[p].includes(refCommonHash)&&!F[p].includes(id(input.complete_parent_files[R+"common.py"]).sha256),"actual hard-pinned reference common "+p);
 const w=".github/workflows/hia-public-tensor-autograd-frontend.yml",oldW=input.complete_parent_files[w],newW=F[w],oldSteps=oldW.slice(oldW.indexOf("    steps:\n")),newSteps=newW.slice(newW.indexOf("    steps:\n"));
 need([...oldSteps.matchAll(/^      -(?: |$)/gm)].length===57&&[...newSteps.matchAll(/^      -(?: |$)/gm)].length===57,"exact fifty-seven original step population");
 for(const e of generated.complete_file_edits[w].complete_edits){
  const b=JSON.parse("{"+e.before+"}"),a=JSON.parse("{"+e.after+"}");const p=Object.keys(b)[0];
  need(Object.keys(b).length===1&&same(Object.keys(b),Object.keys(a))&&same(b[p],id(input.complete_parent_files[p]))&&same(a[p],id(F[p])),"only exact workflow source-pin conversion "+p);
 }
 need(!newW.includes("timeout-minutes: 361")&&oldW.includes("timeout-minutes: 360")&&newW.includes("timeout-minutes: 360"),"original workflow deadline unchanged");
 // Small independent mathematical fixture audit. This is neither native execution
 // nor production Python fallback; it does not model Owner bytes or native lifetimes.
 const count=shape=>shape.reduce((a,b)=>a*b,1),f32=Math.fround;
 const bits=values=>{const b=new Uint8Array(values.length*4),v=new DataView(b.buffer);values.forEach((x,i)=>v.setFloat32(i*4,x,true));return U.identity(b);};
 function shape(a,b){const n=Math.max(a.length,b.length),out=[];for(let i=0;i<n;i++){const x=a[a.length-1-i]??1,y=b[b.length-1-i]??1;if(x!==y&&x!==1&&y!==1)throw Error("SHAPE");out.unshift(x===1?y:x);}return out;}
 function index(out,dim,k){let step=1,idx=0;for(let i=out.length-1;i>=0;i--){const coordinate=k%out[i];k=Math.floor(k/out[i]);const j=i-(out.length-dim.length);if(j>=0){if(dim[j]!==1)idx+=coordinate*step;step*=dim[j];}}return idx;}
 function backward(root,seed){
  const seen=new Set(),order=[];function visit(x){if(seen.has(x))return;seen.add(x);for(const p of x.parents)visit(p);order.push(x);}visit(root);
  const pending=new Map([[root,seed.slice()]]);const add=(node,values)=>{if(!node.requires)return;if(pending.has(node)){const old=pending.get(node);pending.set(node,old.map((v,i)=>f32(v+values[i])));}else pending.set(node,values.slice());};
  for(const x of order.reverse()){if(!pending.has(x))continue;const g=pending.get(x);if(x.op==="create"){if(x.requires){if(!x.grad)x.grad={shape:x.shape.slice(),values:g.slice(),requires:false,parents:[],op:"gradient",grad:null};else x.grad.values=x.grad.values.map((v,i)=>f32(v+g[i]));}continue;}
   if(x.op==="sum")add(x.parents[0],Array(x.parents[0].values.length).fill(g[0]));
   else if(x.op==="relu")add(x.parents[0],g.map((v,i)=>x.parents[0].values[i]>0?v:0));
   else if(x.op==="mul"){for(let side=0;side<2;side++){const p=x.parents[side],other=x.parents[1-side],v=Array(p.values.length).fill(0);for(let k=0;k<g.length;k++){const at=index(x.shape,p.shape,k),oi=index(x.shape,other.shape,k);v[at]=f32(v[at]+f32(g[k]*other.values[oi]));}add(p,v);}}
   else throw Error("unsupported mathematical operation "+x.op);
  }
 }
 for(const testcase of fixture.cases.slice(16)){
  const roles={};let captures=0,refusals=0;const complete=[];
  for(let ordinal=0;ordinal<testcase.actions.length;ordinal++){
   const a=testcase.actions[ordinal];let value=null;
   if(a.op==="create"){need(a.shape.length<=4&&count(a.shape)===a.values.length,"new mathematical shape "+testcase.name+"/"+ordinal);value={op:"create",shape:a.shape.slice(),values:a.values.map(f32),requires:a.requires_grad,parents:[],grad:null};roles[a.id]=value;}
   else if(a.op==="mul"){const left=roles[a.left],right=roles[a.right],sh=shape(left.shape,right.shape);value={op:"mul",shape:sh,values:Array.from({length:count(sh)},(_,k)=>f32(left.values[index(sh,left.shape,k)]*right.values[index(sh,right.shape,k)])),requires:left.requires||right.requires,parents:[left,right],grad:null};roles[a.id]=value;}
   else if(a.op==="relu"){const p=roles[a.input];value={op:"relu",shape:p.shape.slice(),values:p.values.map(x=>x<0?0:x),requires:p.requires,parents:[p],grad:null};roles[a.id]=value;}
   else if(a.op==="sum"){const p=roles[a.input];value={op:"sum",shape:[],values:[p.values.reduce((s,v)=>f32(s+v),0)],requires:p.requires,parents:[p],grad:null};roles[a.id]=value;}
   else if(a.op==="backward"){const root=roles[a.root],seed=a.seed===null?[1]:roles[a.seed].values;need(seed.length===root.values.length,"fixed mathematical seed "+testcase.name+"/"+ordinal);backward(root,seed);}
   else if(a.op==="grad"){value=roles[a.target].grad;if(a.expected===null)need(value===null,"mathematical absent gradient "+testcase.name+"/"+ordinal);else{need(value!==null,"mathematical gradient exists "+testcase.name+"/"+ordinal);roles[a.id]=value;}}
   else if(a.op==="same_grad")need(roles[a.target].grad===roles[a.existing],"source-planned shared canonical gradient "+testcase.name+"/"+ordinal);
   else if(a.op==="clear")roles[a.target].grad=null;
   else if(a.op==="capture")value=roles[a.target];
   else if(a.op==="close")for(const n of a.targets){need(roles[n]!==undefined,"every planned close role "+testcase.name+"/"+ordinal+"/"+n);delete roles[n];}
   else if(a.op==="forget")delete roles[a.target];
   else if(a.op==="collect"){}
   else if(a.op==="mul_refusal"){let refused=false;try{shape(roles[a.left].shape,roles[a.right].shape);}catch(e){if(e.message!=="SHAPE")throw e;refused=true;}need(refused&&a.native_status===2&&a.torch_exception==="RuntimeError","mathematical incompatible shape "+testcase.name+"/"+ordinal);refusals++;}
   else throw Error("unhandled new action "+a.op);
   if(a.expected!==undefined&&a.expected!==null){need(value&&same(value.shape,a.expected.shape)&&value.requires===a.expected.requires_grad&&same(bits(value.values),bits(a.expected.values)),"all independent new binary32 fixture values "+testcase.name+"/"+ordinal);captures++;complete.push({ordinal,shape:value.shape,requires_grad:value.requires,values:value.values,identity:bits(value.values)});}
  }
  need(Object.keys(roles).length===0,"all planned aliases explicitly released "+testcase.name);
  math.push({name:testcase.name,source_actions:testcase.actions.length,mathematical_captures:captures,mathematical_refusals:refusals,complete_binary32_expectations:complete});
 }
 need(math.length===10&&math.reduce((n,r)=>n+r.mathematical_captures,0)===66,"all ten new mathematical source cases");
 return{schema:"heptatorch.public-tensor-basic-operations-source-review.v1",status:"PASS_SOURCE_ONLY",
 actual_source_checks:checks.length,complete_checks:checks,complete_mathematical_fixture_audit:math,
 complete_current_production_identities:Object.fromEntries(Object.entries(generated.complete_files).map(([p,r])=>[p,id(r)])),
 original_baseline_cases_unchanged:8,original_autograd_cases_unchanged:16,new_cases:10,total_cases_per_side:26,
 source_planned_actions_per_side:265,source_planned_captures_per_side:142,source_planned_refusals_per_side:[5,2,5,2],
 workflow_steps_unchanged:57,original_HIA_Owner_Session_journal_unchanged:true,
 Python_executed:false,Python_compilation_executed:false,HIA_or_native_executed:false,Torch_executed:false,
 mathematical_audit_models_Owner_or_saved_lifetime:false,new_runtime_qualification:"PENDING_ACTUAL_ORIGINAL_WORKFLOW"};
}
