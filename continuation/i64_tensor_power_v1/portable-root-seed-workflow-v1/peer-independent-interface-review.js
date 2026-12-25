return async function reviewRootSeedPortablePowerInterface(IO,H) {
const K = {
  "D": {
    "path": "continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/complete-derivation.json",
    "blob_sha": "a629ae79c83f8f4d59b1fa7e64270168240700b1",
    "bytes": 541364,
    "sha256": "4d411b096ed289fca3f13ed69d19051ce62c453c19882aea02086d868167c6d1"
  },
  "necessary": {
    "consumer": {
      "blob_sha": "9b42bd25fcc8abe2531d15af534f15e9fa3424b2",
      "bytes": 40866,
      "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/consume_oracle.py",
      "sha256": "b81cffbd287e8948c3cc66f5ce08531f717ccdc9d361f9da249134b77e485275"
    },
    "consumer_input": {
      "blob_sha": "b9441cb0580a5f9f2abbd1f8a0ddcd1334469a1f",
      "bytes": 12101,
      "path": "continuation/pytorch_portable_wheel_metadata_oracle_v1/input.json",
      "sha256": "9bf56a3efd2a8430d0c41399655ad6e63d47b9911428003c91a853abb9828463"
    },
    "common": {
      "blob_sha": "61f15f1e7451ff46d0d61e0c701ab6b5a40f3071",
      "bytes": 16402,
      "path": "continuation/pytorch_portable_source_oracle_v1/common.py",
      "sha256": "487d207513ee5a58f000b898c15a2c09ff8835f0ccb08e3cfd95bf1c57506e2b"
    },
    "profile": {
      "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
      "bytes": 82855,
      "path": "continuation/integrated_root_seed_profile_v1/build.py",
      "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
    },
    "profile_input": {
      "blob_sha": "e76afc035407fe730a994985db8dc502dd8d6b36",
      "bytes": 141269,
      "path": "continuation/integrated_root_seed_profile_v1/input.json",
      "sha256": "eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"
    },
    "cases": {
      "blob_sha": "959cb89c7c4774fd51ac67920cd1076c317e1a65",
      "bytes": 30123,
      "path": "continuation/i64_tensor_power_v1/functional-v1/cases.json",
      "sha256": "a5aec47157d911263b9657080c84ef8f5e3b364acce28dc3bab2d437277f1381"
    },
    "READY": {
      "path": "continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/READY-manual-controller.json",
      "blob_sha": "b3a6c4a293f43251f17fa8e54bcb4d90f0d157bd",
      "bytes": 218997,
      "sha256": "a6ae5ea6d81d24ed97280d905789912137077a23744e0328d5ab283e17edce62"
    },
    "actions_READY": {
      "blob_sha": "2216c3675868480710f2ebdb600bdaae4d48f908",
      "bytes": 17523,
      "path": "continuation/i64_tensor_power_v1/portable-metadata-actions-v1/READY-actual-workflow.json",
      "sha256": "0b6e623b1d90d2006193a33b48387954744c11acc26c8ec87ff070fa83a9afb7"
    },
    "profile_controls": {
      "blob_sha": "299bf69a9185453e1e886db6842aefd1a4620b44",
      "bytes": 10114,
      "path": "continuation/integrated_root_seed_profile_v1/source_controls.py",
      "sha256": "d8f43e43a743b059207f99fac218406c04f6830eacc639bd29badcfa63b4407b"
    },
    "old_profile_input": {
      "blob_sha": "5e1beee71763ffb3bd3aa7e3986cdbc238b54464",
      "bytes": 136247,
      "path": "continuation/integrated_operator_profile_v1/input.json",
      "sha256": "23c9d122130c6f9453c64c5c043c4963b2146b54fc13849cc7b6fc912280aca6"
    },
    "actions_workflow": {
      "blob_sha": "98e4d2c9f56276990bc9775447ea87e02b5fa8aa",
      "bytes": 26554,
      "path": ".github/workflows/hia-i64-power-portable-metadata-native.yml",
      "sha256": "9c0e5af8e1ab094d6bc832872ca0a87401306a30115467635b160bd5d06c6590"
    }
  }
};

const checks=[], whole=[], raws={}, js={}, defsBy={};
const canon=v=>JSON.stringify(v,(_,x)=>x&&typeof x==="object"&&!Array.isArray(x)?Object.fromEntries(Object.keys(x).sort().map(k=>[k,x[k]])):x);
const same=(a,b)=>canon(a)===canon(b);
const need=(b,name)=>{if(!b)throw new Error(name);checks.push(name);};
const pin3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
const count=(s,t)=>s.split(t).length-1;
const defparts=raw=>{
 const marks=[...raw.matchAll(/^(?:(def|class)\s+([A-Za-z_]\w*)\b|if __name__ == "__main__":)/gm)];
 const out={};
 for(let i=0;i<marks.length;i++)if(marks[i][1]){
  const name=marks[i][2];
  if(name in out)throw new Error("duplicate top-level definition "+name);
  out[name]=raw.slice(marks[i].index,marks[i+1]?.index??raw.length);
 }
 return out;
};
const signature=(body,name)=>{const m=body.match(new RegExp("^def "+name+"\\(([\\s\\S]*?)\\):"));if(!m)throw new Error("signature "+name);return m[1].replace(/\s+/g,"");};
const head=raw=>raw.slice(0,raw.search(/^def /m));
const stringConst=(raw,name)=>{const m=raw.match(new RegExp("^"+name+" = (\"[^\"\\n]*\")$","m"));if(!m)throw new Error("constant "+name);return JSON.parse(m[1]);};
const pyJson=(raw,name)=>{const m=raw.match(new RegExp("^"+name+" = json\\.loads\\(r'''([^]*?)'''\\)","m"));if(!m)throw new Error("JSON constant "+name);return JSON.parse(m[1]);};
const wholeRead=async(role,pin)=>{
 if(!pin||!pin.path||pin.bytes>1048576)throw new Error("finite whole input pin "+role);
 const raw=await IO.read(pin),id=H.identity(raw);
 if(!same(id,pin3(pin)))throw new Error("whole identity "+role);
 return {role,pin,raw};
};
const accept=row=>{need(same(H.identity(row.raw),pin3(row.pin)),"whole three-part identity "+row.role);raws[row.role]=row.raw;whole.push({role:row.role,pin:row.pin});};
const drow=await wholeRead("derivation",K.D);accept(drow);
const D=JSON.parse(drow.raw);
const roles=["support","reference","native","runner","functional_preflight","controller","controller_preflight"];
need(same(D.program_routes.map(x=>x.role),roles),"exact seven program routes");
need(same(D.input_routes.map(x=>x.role),["functional_input","workflow_input"]),"exact two JSON routes");
const specs=[];
for(const r of [...D.program_routes,...D.input_routes])for(const version of ["before","after"])specs.push([r.role+":"+version,r[version]]);
for(const [role,pin]of Object.entries(K.necessary))specs.push(["necessary:"+role,pin]);
const settled=await Promise.allSettled(specs.map(([role,pin])=>wholeRead(role,pin)));
for(let i=0;i<settled.length;i++){const r=settled[i];if(r.status!=="fulfilled")throw r.reason;accept(r.value);}
const expectedEdits={support:4,reference:1,native:1,runner:1,functional_preflight:1,controller:3,controller_preflight:1};
const expectedDefs={support:14,reference:4,native:6,runner:10,functional_preflight:5,controller:26,controller_preflight:7};
const expectedChanges={support:["profile_read"],reference:[],native:[],runner:[],functional_preflight:["main"],controller:[],controller_preflight:[]};
const programResults=[];let literalTotal=0,definitionTotal=0,unchangedTotal=0;
for(const r of D.program_routes){
 const before=raws[r.role+":before"],after=raws[r.role+":after"];
 need(r.edits.length===expectedEdits[r.role],"literal group count "+r.role);
 let forward=before,backward=after;
 for(const e of r.edits){
  need(e.count===1&&e.before.length>0&&e.after.length>0,"one nonempty literal "+r.role+"/"+e.label);
  need(count(forward,e.before)===1,"unique forward literal "+r.role+"/"+e.label);
  forward=forward.replace(e.before,e.after);literalTotal++;
 }
 need(forward===after,"whole exact forward "+r.role);
 for(const e of [...r.edits].reverse()){
  need(count(backward,e.after)===1,"unique inverse literal "+r.role+"/"+e.label);
  backward=backward.replace(e.after,e.before);
 }
 need(backward===before,"whole exact inverse "+r.role);
 const bd=defparts(before),ad=defparts(after);defsBy[r.role]=ad;
 need(same(Object.keys(bd),Object.keys(ad))&&Object.keys(ad).length===expectedDefs[r.role],"whole definition population "+r.role);
 const changed=Object.keys(bd).filter(n=>bd[n]!==ad[n]);
 need(same(changed,expectedChanges[r.role])&&same(changed,r.changed_functions),"exact changed definitions "+r.role);
 const defrows=[];
 for(const name of Object.keys(ad)){
  const row={name,before:H.identity(bd[name]),after:H.identity(ad[name]),unchanged:bd[name]===ad[name]};
  const declared=r.complete_definitions.find(v=>v.name===name);
  need(same(row,declared),"entire definition identities "+r.role+"."+name);
  if(row.unchanged)unchangedTotal++;
  definitionTotal++;defrows.push(row);
 }
 programResults.push({role:r.role,before:r.before,after:r.after,literal_groups:r.edits.length,changed_definitions:changed,definitions:defrows,whole_forward_inverse:true});
}
need(literalTotal===12&&definitionTotal===72&&unchangedTotal===70,"12 literal groups and72 definitions with70 whole unchanged");
const jsonResults=[];
const expectedFields={
functional_input:["file_count","files","full_file_bytes","inputs","parent_source_profile_ready","profile","programs","python_count","source_runtime"],
workflow_input:["file_bytes","file_count","files","fixed","ownership","profile","programs","python_count"]};
for(const r of D.input_routes){
 const before=JSON.parse(raws[r.role+":before"]),after=JSON.parse(raws[r.role+":after"]);
 js[r.role+":before"]=before;js[r.role+":after"]=after;
 need(same(before,r.before_value)&&same(after,r.after_value),"both complete JSON values "+r.role);
 need(same(Object.keys(before),Object.keys(after)),"complete JSON key population "+r.role);
 const changed=Object.keys(before).filter(k=>!same(before[k],after[k]));
 need(same(changed,expectedFields[r.role])&&same(changed,r.changed_fields),"exact top-level changed fields "+r.role);
 const forward=JSON.parse(JSON.stringify(before)),inverse=JSON.parse(JSON.stringify(after));
 for(const key of changed){forward[key]=after[key];inverse[key]=before[key];}
 need(JSON.stringify(forward,null,2)+"\n"===raws[r.role+":after"],"complete serialized forward JSON "+r.role);
 need(JSON.stringify(inverse,null,2)+"\n"===raws[r.role+":before"],"complete serialized inverse JSON "+r.role);
 const unchanged=Object.keys(before).filter(k=>!changed.includes(k));
 for(const key of unchanged)need(same(before[key],after[key]),"preserved complete field "+r.role+"."+key);
 jsonResults.push({role:r.role,before:r.before,after:r.after,changed_fields:changed,preserved_fields:unchanged,whole_forward_inverse:true});
}
const F=js["functional_input:after"],FO=js["functional_input:before"],W=js["workflow_input:after"],WO=js["workflow_input:before"];
const PI=JSON.parse(raws["necessary:profile_input"]),PO=JSON.parse(raws["necessary:old_profile_input"]);
const CI=JSON.parse(raws["necessary:consumer_input"]),cases=JSON.parse(raws["necessary:cases"]);
const ready=JSON.parse(raws["necessary:READY"]),actions=JSON.parse(raws["necessary:actions_READY"]),WF=JSON.parse(raws["necessary:actions_workflow"]);
const S=defsBy.support,R=defsBy.runner,N=defsBy.native,C=defsBy.controller,Ref=defsBy.reference;
const P=defparts(raws["necessary:profile"]),PC=defparts(raws["necessary:profile_controls"]);
const Consumer=defparts(raws["necessary:consumer"]),Common=defparts(raws["necessary:common"]);
const maps={};
function census(label,value,expected,bytekey){
 const rows=value.files,paths=rows.map(p=>p.path);
 need(same(paths,[...new Set(paths)].sort()),"unique sorted descriptor paths "+label);
 const counts=[rows.length,rows.filter(p=>p.path.endsWith(".py")).length,rows.reduce((a,p)=>a+p.bytes,0)];
 need(same(counts,expected)&&value.file_count===counts[0]&&value.python_count===counts[1]&&value[bytekey]===counts[2],"independent descriptor census "+label);
 for(const p of rows)need(same(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"]),"exact four descriptor fields "+label+"/"+p.path);
 maps[label]=Object.fromEntries(rows.map(p=>[p.path,p]));
 return {file_count:counts[0],python_count:counts[1],bytes:counts[2]};
}
const censusF=census("functional",F,[187,90,28754101],"full_file_bytes");
const censusW=census("controller",W,[197,97,29106989],"file_bytes");
const censusP=census("profile",PI,[118,48,24697305],"full_file_bytes");
need(FO.files.length===174&&WO.files.length===181,"predecessor174 and181 descriptor populations");
for(const p of FO.files)need(same(maps.functional[p.path],p),"functional retains complete predecessor descriptor "+p.path);
for(const p of WO.files)need(same(maps.controller[p.path],p),"controller retains complete predecessor descriptor "+p.path);
for(const p of F.files)need(same(maps.controller[p.path],p),"controller contains complete functional descriptor "+p.path);
for(const p of PI.files)need(same(maps.functional[p.path],p),"functional contains current profile descriptor "+p.path);
for(const p of CI.files)need(same(maps.functional[p.path],p),"functional contains current consumer descriptor "+p.path);
const fpin=D.input_routes.find(x=>x.role==="functional_input").after;
need(same(maps.controller[fpin.path],fpin)&&same(W.fixed.functional_input,fpin),"complete functional input in controller closure");
for(const [name,p]of Object.entries(F.programs))need(same(maps.functional[p.path],p),"exact selected functional program "+name);
for(const [name,p]of Object.entries(F.inputs))need(same(maps.functional[p.path],p),"exact selected functional input "+name);
for(const [name,p]of Object.entries(W.fixed))need(same(maps.controller[p.path],p),"exact selected controller fixed input "+name);
for(const r of D.program_routes){
 const p=r.after,table=["controller","controller_preflight"].includes(r.role)?maps.controller:maps.functional;
 need(same(table[p.path],p),"actual reviewed successor body is selected "+r.role);
}
need(same(W.retained_files,WO.retained_files)&&same(W.retained_files,PI.retained_files)&&W.retained_files.length===68,"all68 retained descriptors unchanged");
need(W.retained_commit===WO.retained_commit&&W.retained_commit===PI.retained_commit&&W.retained_tree===WO.retained_tree&&W.retained_tree===PI.retained_tree,"retained commit/tree unchanged");
need(W.retained_file_count===68&&W.retained_file_bytes===W.retained_files.reduce((a,p)=>a+p.bytes,0),"retained full descriptor bytes");
const profile=stringConst(raws["support:after"],"PROFILE");
need(profile==="operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"&&F.profile===profile&&W.profile===profile&&PI.profile===profile,"exact current profile domain");
need(stringConst(raws["support:after"],"CASE_PROFILE")==="operator-inputs-gc-i64-tensor-power-v1"&&cases.profile==="operator-inputs-gc-i64-tensor-power-v1","original case profile is separate and unchanged");
need(same(F.cases,FO.cases)&&same(F.cases,K.necessary.cases),"entire original case carrier identity");
need(cases.case_count===37&&cases.cases.length===37&&cases.primary_calls===111&&cases.forms.length===3&&same(cases.forms,["method","function","operator"])&&cases.expected_refusals===0,"original37 recipes and111 public calls");
need(F.case_count===37&&F.primary_calls===111&&same(F.forms,cases.forms)&&F.dtype==="int64"&&F.requires_grad===false&&F.overload==="pow.Tensor_Tensor","unchanged finite Tensor/Tensor I64 workload");
need(same(F.client14,FO.client14)&&same(F.client14,PI.client14)&&same(PI.client14,PO.client14)&&Object.keys(F.client14).length===14,"all14 current client identities remain exact");
need(same(PI.unchanged_objects,PO.unchanged_objects)&&Object.keys(PI.unchanged_objects).length===44,"all44 original object expectations unchanged");
need(same(PI.limits,PO.limits)&&Object.keys(PI.limits).length===14,"all14 original limits unchanged");
need(same(PI.retained_files,PO.retained_files)&&same(PI.budgets,PO.budgets),"whole prior profile retained dependency and budget contracts unchanged");
need(same(F.source_runtime,PI.after_runtime)&&same(F.source_runtime,pyJson(raws["necessary:profile"],"EXPECTED_RUNTIME")),"new aggregate three identities align");
need(same(PI.after_counts,{functions:4230,blocks:43460,instructions:199786})&&PI.external_calls===22463,"current source count and external call input contract");
need(same(pyJson(raws["controller:after"],"FIXED"),W.fixed),"entire controller constant dictionary equals current input");
need(same(F.programs.profile,K.necessary.profile)&&same(F.inputs.profile,K.necessary.profile_input)&&same(W.fixed.profile,F.programs.profile)&&same(W.fixed.profile_input,F.inputs.profile),"same current profile selected throughout");
need(same(F.programs.portable_oracle,K.necessary.consumer)&&same(F.inputs.portable_oracle,K.necessary.consumer_input)&&same(W.fixed.consumer,F.programs.portable_oracle)&&same(W.fixed.consumer_input,F.inputs.portable_oracle),"same unchanged nine-argument metadata consumer selected");
need(same(F.programs.portable_common,K.necessary.common)&&same(W.fixed.common,F.programs.portable_common)&&same(CI.programs.common,F.programs.portable_common),"common context implementation remains frozen");
need(same(CI.producer.program,F.programs.oracle)&&same(CI.producer.input,F.inputs.oracle)&&same(CI.producer.program,D.portable_authority.producer)&&same(CI.producer.input,D.portable_authority.producer_input),"selected canonical wheel-metadata producer authority; old failed producer is not selected");
need(CI.consumer_job==="portable-pytorch-source-oracle"&&CI.consumer_scope==="heptatorch-portable-pytorch-source","real portable current job and scope contract");
need(signature(P.read_profile,"read_profile")==="repository,input_path,input_sha256,profile_root,*,profile=PROFILE","actual four-position profile reader plus explicit profile keyword");
need(signature(Consumer.read_installation,"read_installation")==="repository,input_path,input_sha256,origin_path,origin_sha256,producer_checkout,artifact_root,artifact_archive,output","actual nine-position portable read");
need(signature(Consumer.run,"run")==="repository,input_path,input_sha256,origin_path,origin_sha256,producer_checkout,artifact_root,artifact_archive,output","actual nine-position portable run");
need(signature(R.run,"run")==="repository,input_path,input_sha256,oracle_binding_path,oracle_binding_sha256,profile_root,output"&&signature(R.read_complete,"read_complete")==="repository,input_path,input_sha256,oracle_binding_path,oracle_binding_sha256,profile_root,output","actual seven-position functional run/read");
need(signature(N.run_native,"run_native")==="repository,input_path,input_sha256,profile_root,request_path,reference_output,output"&&signature(N.read_native,"read_native")==="repository,input_path,input_sha256,profile_root,request_path,reference_output,output","actual seven-position native run/read");
need(signature(PC.verify_source,"verify_source")==="A,I,bodies,source,client,builder,units,repository,custody","unchanged nine-position strict source control");
const oldSD=defparts(raws["support:before"]);
need(S.profile_read===oldSD.profile_read.replace("dict(functions=4230, blocks=43460, instructions=199784)","dict(functions=4230, blocks=43460, instructions=199786)"),"profile_read only exact199784 to199786 count guard");
need(count(oldSD.profile_read,"instructions=199784")===1&&count(S.profile_read,"instructions=199786")===1&&!S.profile_read.includes("instructions=199784"),"strict current guard; no old count alternative");

const has=(label,body,values)=>{for(const value of values)need(body.includes(value),label+" / "+value);};
has("profile result shape",S.profile_read,['.read_profile(', 'profile=PROFILE','value["units"] == 53','value["external_calls"] == 22463','value["all44_original_objects_exact_each"] is True','value["all108_tool_processes_stopped"] is True','value["all114_product_instances_read"] is True','value["all57_products_equal"] is True','value["complete_client14"]','I["client14"]']);
has("real producer complete return",P.read_profile,['source = read_source(','"heptatorch.integrated-operator-profile.readback.v1"','runtime_counts=EXPECTED_COUNTS, units=53, external_calls=22463','all44_original_objects_exact_each=True, all108_tool_processes_stopped=True','all114_product_instances_read=True, all57_products_equal=True','full_report=dict(path=str(output / "PROFILE.json"), **identity(raw), value=report)','stable JSON-native values']);
has("strict actual SOURCE condition",PC.verify_source,['sys.version_info[:2] == (3, 12)','sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode','integrated SOURCE runs under actual CPython3.12 -I -S -B']);
has("strict bootstrap defaults",S.bootstrap,['site=False','sys.implementation.name == "cpython"','bool(sys.flags.no_site) is (not site)','sys.flags.isolated','sys.flags.dont_write_bytecode']);
need(count(raws["reference:after"],"site=True")===1,"reference has exactly one explicit site-enabled bootstrap");
for(const role of ["support","native","runner","controller","functional_preflight","controller_preflight"])need(!raws[role+":after"].includes("site=True"),"no site-enabled override in "+role);
for(const call of [".profile_read(", ".read_profile(", ".read_source(", ".oracle_read(", ".read_installation("])need(!raws["reference:after"].includes(call),"reference never invokes strict profile or portable reader "+call);
for(const call of [".oracle_read(", ".read_installation("])need(!raws["native:after"].includes(call),"native child never invokes real-context portable reader "+call);
has("real consumer context",Common.consumer_context,['sys.flags.no_site == 1','job = {name: os.environ.get(name) for name in CONTEXT_KEYS}','job["GITHUB_JOB"] == spec["consumer_job"]','Path(os.environ["GITHUB_WORKSPACE"]).resolve() == root','spec["consumer_scope"]','GITHUB_RUN_ATTEMPT']);
has("actual parent context",R.paths,['.consumer_context(root, oracle_root, spec, "read")','Path(os.environ["RUNNER_TEMP"]).resolve()','"heptatorch-i64-power-portable-values-"','not output.is_relative_to(p) and not p.is_relative_to(output)']);
has("reference command real site domain",R.command_reference,['request["python"], "-I", "-B"','I["programs"]["reference"]["path"]']);
need(!R.command_reference.includes('"-S"'),"actual Torch reference command retains site");
has("native command actual strict domain",R.command_native,['"-I", "-S", "-B"','I["programs"]["native"]["path"]']);
has("controller actual strict environment",C.bootstrap,['sys.flags.no_site == 1','sys.flags.isolated == 1','Path.cwd() == root']);
has("controller real public context",C.current_paths,['os.environ','consumer_context','CURRENT_ENV']);
has("controller strict original commands",C.original_command,['"-I", "-S", "-B"','"portable_run"','"portable_read"','--read-output','installation-readback.json','--oracle-binding']);
has("controller strict entry",C.execute_controller,['"-I", "-S", "-B"','context_command(env, argv)','CONTROLLER_SECONDS + GRACE_SECONDS']);
has("portable complete return matches fixed initial read",S.oracle_read,['result = P.read_installation(','binding["producer_checkout"], binding["artifact_root"]','binding["artifact_archive"], oracle_root','A.same(result, saved)','A.same(result["consumer_context"], job)','result["status"] == P.READ_PASS','result["exact_source_oracle_qualification"] is True','result["portable_installed_oracle_qualification"] is True','result["native_numeric_qualification"] is False','original["producer_context"]','result["producer_context"]']);
has("consumer current and historical domains",Consumer.read_installation,['job = A.consumer_context(root, output, I, "read")','A.same(report["consumer_context"], job)','origin["producer"]["context10"]','report["producer_context"]','"PASS_COMPLETE_FAILED_PORTABLE_SOURCE_RETENTION"','report["exact_source_oracle_qualification"] is False','report["portable_installed_oracle_qualification"] is False','only full exact-source portable installation success admits a reusable oracle']);
has("consumer complete export and installation before authority",Consumer.read_installation,['exported = verify_export(','fresh = validate_installation(','A.same(exported, original)','complete_processes=complete_processes','original_context_invoked','historical_inodes_recreated']);
has("initial read before binding",C.preparation_branch,['"portable_run"','"portable_read"','actual initial complete portable read succeeded','report["installation_readback"] = read_pin']);
has("binding uses actual separately saved whole read",C.make_binding,['installation_readback','installation_report','schema','artifact_archive']);
has("separate read output remains outside roots",Consumer.main,['args.read_output is not None','not target.is_relative_to(root)','args.output, args.repository, args.producer_checkout, args.artifact_root']);
has("parent whole read before and after",R.run,['S.oracle_read(','S.profile_read(','S.inspect_reference(','N.read_native(','S.oracle_binding(','native_numeric_qualification','retention_error']);
has("parent stopped pure read",R.read_complete,['S.oracle_read(','S.profile_read(','N.read_native(','terminal(A, custody, modules','running_descendants_after_cleanup','PASS_COMPLETE_FAILED_PORTABLE_POWER_FUNCTIONAL_RETENTION','whole actual request bound to the current portable installation and historical source build']);
has("native values and metadata",N.read_native,['len(report["records"]) == 111 and len(report["cases"]) == 37','A.same(value["metadata"], expected["default"])','value["version"] == expected["version"]','value["signed_values"] == expected["signed_values"]','record["expected_command"] == [150, 1, 8','all37_eight_table_zero_conditions_replayed=True','all_original_Owner_bytes_read=True','modules["release"].released','native_numeric_qualification=False']);
has("complete native transport",N.verify_transport,['request','response','binary','records']);
has("actual failure observations retained",N.make_public_run,['expected_reference=expected','self.current_operation["actual_observed"]','current-operation-failure.json','traceback.format_exc()','self.failed_operation = value']);
has("native failure and cleanup retained",N.run_native,['"FAILURE.json"','current_operation_failure','exact_eight_table_counts','private_client_context_closed','active.session.close()']);
has("original stopped reader remains",R.terminal,['"timed_out" not in value and "execution_error" not in value','B.stopped(','supervisor-mirror.stdout','runner.stdout']);
has("two independent OS preparation branches",C.prepare_parallel,['for name in ("hia", "portable")','subprocess.Popen(','env=L["current_environment"]','S.ProcessTree','all_exact_incarnations_stopped','X["B"].stopped(','complete-parallel-preparation.json']);
need(!raws["controller:after"].includes("ThreadPoolExecutor")&&!raws["controller:after"].includes("threading.Thread"),"no threaded alarms or redirected-global concurrency");
has("complete controller failure retains original state",C.run_controller,['need(run["stopped"] is True','original full collector read completed','write_new(paths["controller"] / "FAILURE.json"','original_outputs_retained=True','native_numeric_qualification=False']);
has("original full child environment exact",C.preparation_branch,['os.environ == env']);
const guardedCalls={};
for(const role of ["reference","native","runner","controller"])guardedCalls[role]={
 profile_read_calls:count(raws[role+":after"],".profile_read("),
 oracle_read_calls:count(raws[role+":after"],".oracle_read("),
 site_true_calls:count(raws[role+":after"],"site=True")};
need(guardedCalls.reference.profile_read_calls===0&&guardedCalls.reference.oracle_read_calls===0&&guardedCalls.reference.site_true_calls===1,"reference separate from complete source read execution");
need(guardedCalls.native.oracle_read_calls===0&&guardedCalls.native.site_true_calls===0&&guardedCalls.runner.site_true_calls===0,"native and current parent strict read domain");
const expectedProfileCounts={functions:4230,blocks:43460,instructions:199786};
need(same(ready.exact_source_cascade.derivation,K.D),"final READY binds exact reviewed derivation");
need(same(ready.execution.controller,W.programs.controller)&&same(ready.execution.input,D.input_routes[1].after)&&same(ready.execution.functional_input,fpin),"final READY binds current programs and both inputs");
need(ready.exact_source_cascade.literal_groups===12&&ready.exact_source_cascade.complete_original_functions===72&&ready.exact_source_cascade.complete_unchanged_original_functions===70,"final READY accurately describes exact changes");
need(ready.execution.actual_workflow_included===false&&ready.actual_selection.created===false&&ready.actual_selection.fixture_provided===false&&ready.actual_selection.old_wheel_or_native_qualification_transferred===false,"no new actual selection, workflow or predecessor qualification in READY");
need(same(ready.selected_profile.counts,expectedProfileCounts)&&same(ready.selected_profile.aggregate,F.source_runtime),"final READY exact current runtime identity and guard");
need(same(F.budgets,FO.budgets)&&same(W.phase_caps,WO.phase_caps)&&same(W.branch_caps,WO.branch_caps)&&same(W.budget,WO.budget),"all original inner caps and historical ledger unchanged");
need(same(W.phase_caps,{hia:4200,portable_run:4200,portable_read:2400,functional_run:7800,functional_read:4200})&&same(W.branch_caps,{hia:4320,portable:6720}),"exact unchanged phase and independent branch caps");
need(CI.budgets.run===4200&&CI.budgets.read===2400&&F.outer_seconds===7800&&F.read_seconds===4200&&F.oracle_read_seconds===2400&&F.profile_read_seconds===600&&F.native_seconds===600&&F.reference_seconds===600,"full portable initial run/read and functional caps remain distinct");
need(F.budgets.serial_run_explicit_seconds===2*2400+4*600&&F.budgets.serial_run_remaining_seconds===600&&F.budgets.serial_read_explicit_seconds===2400+2*600&&F.budgets.serial_read_remaining_seconds===600,"whole functional critical budgets independently recomputed");
need(W.budget.core_critical_seconds===Math.max(4200,4200+2400)+7800+4200&&W.budget.core_critical_seconds===18600,"parallel core310 minutes, not serial340");
need(W.budget.guarded_critical_seconds===Math.max(4320,6720)+30+60+7800+4200&&W.budget.guarded_critical_seconds===18810,"guarded branch and full collector critical path");
need(W.controller_seconds===18900&&W.grace_seconds===30&&W.budget.controller_bookkeeping_seconds===90,"complete controller315 minutes plus30-second outer stop");
has("original declared live envelopes",head(raws["controller:after"]),['CONTROLLER_SECONDS = 18900','GRACE_SECONDS = 30','BRANCH_CAPS = dict(hia=4320, portable=6720)']);
has("functional real caps",R.main,['7800 if args.mode == "run" else 4200']);
const job=WF.jobs["portable-pytorch-source-oracle"],steps=job.steps.map(x=>x["timeout-minutes"]);
need(same(steps,[7,24,6,316,1,5])&&job["timeout-minutes"]===360&&steps.reduce((a,b)=>a+b,0)===359,"whole published actual Actions359/360 contract");
need(actions.actual_outer_budget.total_step_minutes===359&&same(actions.actual_outer_budget,D.budgets.published_actual_Actions_budget_359),"actual published Actions budget kept separate from manual predecessor");
need(W.budget.total_step_minutes===357&&D.budgets.future_Actions_must_preserve_published_359_not_reuse_legacy_357===true,"357 retained only as historical manual ledger");
need(18900+30+20===18950&&18950<316*60,"published wrapper20 and full controller stop fit316-minute stage");
const callContracts=[
 {caller:"support.profile_read",callee:"profile.read_profile",positional:4,keyword:"profile",caller_file:F.programs.support,callee_file:F.programs.profile,caller_body:H.identity(S.profile_read),callee_body:H.identity(P.read_profile)},
 {caller:"support.oracle_read",callee:"consumer.read_installation",positional:9,caller_file:F.programs.support,callee_file:F.programs.portable_oracle,caller_body:H.identity(S.oracle_read),callee_body:H.identity(Consumer.read_installation)},
 {caller:"functional.run/read_complete",callee:"native.read_native",positional:7,caller_file:F.programs.runner,callee_file:F.programs.native,caller_body:H.identity(R.read_complete),callee_body:H.identity(N.read_native)},
 {caller:"producer.source_value",callee:"controls.verify_source",positional:9,caller_file:F.programs.profile,callee_file:PI.programs.source_controls,caller_body:H.identity(P.source_value),callee_body:H.identity(PC.verify_source)},
 {caller:"functional.paths/oracle_read",callee:"common.consumer_context",positional:4,caller_file:F.programs.runner,callee_file:F.programs.portable_common,caller_body:H.identity(R.paths),callee_body:H.identity(Common.consumer_context)}
];
const unique=new Map(whole.map(x=>[x.pin.blob_sha,x.pin]));
return {
 schema:"heptatorch.portable-root-seed-power.independent-interface-peer.v1",
 status:"PASS_FINITE_STATIC_INTERFACE_REVIEW",
 review_subject:{READY:K.necessary.READY,derivation:K.D,functional_input:fpin,controller_input:D.input_routes[1].after,selected_profile:profile,source_runtime:F.source_runtime},
 role_boundary:{
  current_seven_program_successor_author:"source33_branch_recovery",
  current_peer:"native_held_review",
  current_successor_programs_authored_by_peer:false,
  earlier_contributions:"The peer previously authored the86 source composition and an ancestor portable controller, and reviewed ancestor interfaces. This review independently checks source33's present seven-program adaptation; it is not a fully independent re-audit of the entire source or controller lineage.",
  prior_source_semantics_reaudited:false,
  author207_file_replay_repeated:false
 },
 complete_whole_inputs:whole,
 whole_input_census:{logical_count:whole.length,logical_bytes:whole.reduce((a,x)=>a+x.pin.bytes,0),unique_blob_count:unique.size,unique_bytes:[...unique.values()].reduce((a,p)=>a+p.bytes,0)},
 checks:{count:checks.length,ordered_labels_sha256:H.identity(JSON.stringify(checks,null,2)+"\n").sha256},
 complete_program_pairs:programResults,
 complete_input_differences:jsonResults,
 exact_changes:{literal_groups:literalTotal,complete_definitions:definitionTotal,unchanged_definitions:unchangedTotal,only_changed_definitions:["support.profile_read","functional_preflight.main"],strict_instruction_count:{before:199784,after:199786},CASE_PROFILE:cases.profile},
 descriptor_scope:{functional:censusF,controller:censusW,profile:censusP,retained_files:68,retained_bytes:W.retained_file_bytes,old_functional174_preserved:true,old_controller181_preserved:true,complete_new_profile118_descriptors_bound:true,all197_runtime_bodies_reread:false,retained68_bodies_reread:false},
 exact_workload:{case_carrier:F.cases,cases:37,forms:F.forms,calls:111,overload:F.overload,dtype:F.dtype,requires_grad:false,expected_refusals:0,case_bytes_changed:false,full14_clients_unchanged:true,original44_objects_unchanged:true,original14_limits_unchanged:true,metadata_values_version_Owner_transport_and_stopped_read_bodies_unchanged:true},
 call_contracts:callContracts,
 execution_domains:{
  selected_portable_consumer:F.programs.portable_oracle,selected_portable_input:F.inputs.portable_oracle,selected_original_producer:F.programs.oracle,selected_original_producer_input:F.inputs.oracle,
  reference:{flags:["-I","-B"],site:true,bootstrap:"reference, site=True",profile_reader_invoked:false,portable_reader_invoked:false,Torch_numerical_observer_only:true},
  native:{flags:["-I","-S","-B"],site:false,complete_profile_reads:true,portable_reader_invoked:false},
  parent:{flags:["-I","-S","-B"],site:false,real_current_consumer_context:true,full9_argument_portable_read_before_after_and_final:true},
  controller:{flags:["-I","-S","-B"],two_independent_OS_preparation_monitors:true,exact_current_context_and_scope:true,initial_readback_external_to_verified_trees:true},
  actual_static_call_census:guardedCalls,
  strict_SOURCE_flags_preserved:true,
  historical_producer_context_never_substituted_for_current_consumer:true,
  failed_source_or_retention_only_result_rejected_for_numerical_admission:true
 },
 budget:{
  unchanged_phase_caps:W.phase_caps,unchanged_branch_caps:W.branch_caps,
  preparation_core_seconds:6600,functional_run_seconds:7800,functional_read_seconds:4200,
  core_critical_seconds:18600,guarded_critical_seconds:18810,controller_bookkeeping_seconds:90,
  controller_seconds:18900,outer_stop_grace_seconds:30,
  historical_manual_ledger_minutes:357,
  independently_whole_read_published_Actions:{ready:K.necessary.actions_READY,workflow:K.necessary.actions_workflow,stage_minutes:steps,sum_minutes:359,job_minutes:360,controller_wrapper20_plus_core18900_plus_grace30_fits316:true},
  new_actual_outer_created_by_this_successor:false,
  new_outer_must_explicitly_cascade_new_pins_and_keep_published359_budget:true,
  duration_or_resource_sufficiency_measured:false
 },
 conclusion:"No confirmed interface blocker was found in the specified final seven-program/two-input successor. Complete raw forward/inverse changes, exact profile and portable authority, real site/no-site domains, preserved finite numerical/Owner/stop gates and the separate historical versus published budget domains match their fixed inputs.",
 limitations:{
  actual_CPython_execution:false,actual_HIA_execution:false,actual_Torch_execution:false,
  actual_download_or_installation:false,actual_selected_successful_origin_provided:false,
  actual_native_numeric_qualification:false,full_PyTorch_qualification:false,
  predecessor_wheel_qualification_transferred:false,new_protocol_memory_or_numerical_cases:false,
  original_Actions_log_or_artifact_requests:false,reference_or_workflow_publication:false,
  independent_all_197_runtime_or_68_retained_body_audit:false
 }
};
}
