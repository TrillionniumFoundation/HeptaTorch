async function deriveCFGDownstream(IO,H,upstream){
  "use strict";
  const FIXED = {
  "B": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/source-cascade-v1/batch_source.py",
    "blob_sha": "a55fbc86c6b570bf807145bff5e07a7ad6a6269e",
    "bytes": 34721,
    "sha256": "0d89a54f87deb395db6809be93be7c15544308d60a908801597d2c7e7797b325"
  },
  "BI": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/source-cascade-v1/input.json",
    "blob_sha": "040efade57a752169cd54cb7b8b3ff62f65ef9d1",
    "bytes": 308417,
    "sha256": "6d3df0391ee7fbe10bcf99b40a96f90ef4d412a6404c6a5734129dc0da0f4529"
  },
  "M": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/observing-source-v1/materialize_source.py",
    "blob_sha": "77e07bbe6a0b00e8cbed5138cc74300de6397a90",
    "bytes": 37424,
    "sha256": "cd9fc9197ea6015c6c14d8387905083a0401e9a4f3c9c6d8ad7eb208c54436fd"
  },
  "MI": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/observing-source-v1/input.json",
    "blob_sha": "002a9334a8847b4e397e611ac1a9d972b506077b",
    "bytes": 370228,
    "sha256": "f2e5d8beb22dd83cc05211be74be3842fc2c2ff11e6d3e5bb8027f361ba208ca"
  },
  "Q": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
    "blob_sha": "654f104d08f9167ca9897452c9c0aed414ebff25",
    "bytes": 50745,
    "sha256": "1ab9622b168737845b15480a81d71f05953bcb091f76bfc1511dd96b60d6642a"
  },
  "QI": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "7f04f1365978e008af768e9a2352e1059dfbeb87",
    "bytes": 346129,
    "sha256": "f3982bc7294d92ce20404785e3716625c58384ed7e9cc0925ebbeafcea1013f9"
  },
  "Outer": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/outer-source-adapter-v1/workflow.py",
    "blob_sha": "db25c825f537964b6b507a70e4cc09741b5a5348",
    "bytes": 43737,
    "sha256": "d4e53f7e29beeb1e040f9a9395603773564142eb9e53357517eb0008de5ba486"
  },
  "PF": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/outer-source-adapter-v1/preflight.py",
    "blob_sha": "6f684f60e4a612c91817cd9bc3152ea981f28973",
    "bytes": 18236,
    "sha256": "05e722c7dc84056b636358578a76c781e8f8f6b3f1597b5090cdceaf2bc2ba5e"
  },
  "W": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "0fbd048fbbd85e725d7b28c4b4a8b9b405c99780",
    "bytes": 419126,
    "sha256": "1d032bf2db1ecc92d19790b0c0bb9328493922fe4dd024e595540e9f271d4e52"
  },
  "YAML": {
    "path": ".github/workflows/hia-main4396-observing-source-two-cold.yml",
    "blob_sha": "f198749d9edd1a5de82c9ed64242dbef2ce935f3",
    "bytes": 256611,
    "sha256": "39d99787ed5a952c1d827d3679504e65cafc79a173cb0b97c99e8168b5a77400"
  },
  "OriginalMI": {
    "path": "continuation/main64_object_layout_observation_v1/source-binding-v1/input.json",
    "blob_sha": "7e84b59759557285ca8e86f8fef50892e4ca644c",
    "bytes": 187302,
    "sha256": "e859da528d8a88e119b3c2be2e733e5bbbfe7d9b3ce4ba825b5a5d67fa55f2e1"
  },
  "OriginalQI": {
    "path": "continuation/main64_object_layout_observation_v1/cold-source-adapter-v1/input.json",
    "blob_sha": "dce6602216b975b0682dc978911f8f1207512ecc",
    "bytes": 162504,
    "sha256": "938fd1337f1505a321f373ba831f8fa63cfe3c415786c3d04757333eda7b634c"
  },
  "OriginalW": {
    "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
    "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
    "bytes": 230349,
    "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
  },
  "FI": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/production-v1/input.json",
    "blob_sha": "67e25af8816efbea0dadfa3ebdf8d6d8a1870e6a",
    "bytes": 324959,
    "sha256": "45b860969ceca83e76a42411d54cca09a76a007b406d562e1c183e07accba6eb"
  },
  "SD": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/production-v1/complete-source-derivation.json",
    "blob_sha": "f3eac2cbb21171bcca4f83fde8919f68be394cd6",
    "bytes": 622849,
    "sha256": "491a7214f13877a6c331e1cec1f1fcb8b2897b7fe54664980ea9dbd659d05c09"
  },
  "SR": {
    "path": "continuation/main64_bn_nll_gather_affine_source_v1/production-v1/READY-source.json",
    "blob_sha": "45220a4360d1ba3adb992fa38da56f5ec2880e35",
    "bytes": 434875,
    "sha256": "72a231ffcec457140fe372a8c4db6abe72e300ae962eac08003e466f317e5890"
  },
  "OI": {
    "path": "continuation/main64_bn_nll_gather_affine_source_cold_v1/original-object-domain-v1/input-four-component-source82.json",
    "blob_sha": "3c2c6506c25a9d3aa25eb5f6ebfe8c81eeb9fb41",
    "bytes": 21853,
    "sha256": "8943428f81c9a530ef6724ffc4a176c295bba2c9e22689e0a7219060c45c5e83"
  }
};
  const PREFIX="continuation/main64_bn_nll_gather_affine_source_cfg_reuse_cold_v1/";
  let checks=0;const reads=[];
  const require=(ok,msg)=>{checks++;if(!ok)throw Error("CFG downstream binding: "+msg);};
  const canonical=v=>v===null||typeof v!=="object"?JSON.stringify(v):Array.isArray(v)?"["+v.map(canonical).join(",")+"]":"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";
  const equal=(a,b,msg)=>require(canonical(a)===canonical(b),msg);
  const copy=v=>JSON.parse(JSON.stringify(v));
  const json=v=>JSON.stringify(v,null,2)+"\n";
  function validPin(p){
    require(p&&Object.keys(p).sort().join(",")==="blob_sha,bytes,path,sha256","complete pin fields");
    require(typeof p.path==="string"&&p.path&&!p.path.startsWith("/")&&!p.path.includes("\\")&&p.path.split("/").every(x=>x&&x!=="."&&x!==".."),"safe immutable path");
    require(Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"typed complete identity");
    if(p.bytes===0)require(p.blob_sha==="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"&&p.sha256==="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855","canonical empty file");
  }
  async function read(pin){validPin(pin);const raw=await IO.read(pin);equal(H.identity(raw),{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},"whole three identities "+pin.path);reads.push(pin);return raw;}
  const raws={};for(const role of Object.keys(FIXED))raws[role]=await read(FIXED[role]);
  require(upstream&&Object.keys(upstream).sort().join(",")==="BI,Batch,CFG,Pool,derivation","all final upstream roles");
  const uraw={};for(const role of Object.keys(upstream))uraw[role]=await read(upstream[role]);
  require(upstream.Batch.path==="continuation/main64_source_batch_cfg_lexical_reuse_v1/batch_source.py"&&upstream.BI.path==="continuation/main64_source_batch_cfg_lexical_reuse_v1/input.json"&&upstream.CFG.path==="continuation/main64_source_batch_cfg_lexical_reuse_v1/exact_cfg_lexemes.py","fixed scoped performance namespace");
  require(upstream.Pool.path==="continuation/main64_source_batch_pool_dominators_hoist_v1/scoped-module-v1/pool_dominators.py","one fixed Pool helper path");
  const obj={};for(const role of ["BI","MI","QI","W","OriginalMI","OriginalQI","OriginalW","FI","SD","SR","OI"])obj[role]=JSON.parse(raws[role]);
  const BI=JSON.parse(uraw.BI),UD=JSON.parse(uraw.derivation);
  equal(BI.program,upstream.Batch,"real Batch input program");
  equal(UD.before.Batch,FIXED.B,"derivation exact current4400 Batch before");
  equal(UD.before.input,FIXED.BI,"derivation exact current4400 BI before");
  equal(UD.after.Batch,upstream.Batch,"derivation final Batch");
  equal(UD.after.input,upstream.BI,"derivation final BI");
  equal(UD.after.CFG_helper,upstream.CFG,"derivation final CFG");
  equal(UD.after.Pool_helper,upstream.Pool,"derivation final Pool");
  for(const k of Object.keys(obj.BI).filter(k=>!["program","files","file_count","python_count","full_file_bytes"].includes(k)))equal(BI[k],obj.BI[k],"Batch unchanged field "+k);
  require(BI.stage_rows.length===9&&BI.process_seconds===600,"nine stages and original600");
  equal(BI.stage_rows[8].program,obj.FI.program,"true final4400 program");
  equal(BI.stage_rows[8].input,FIXED.FI,"true final4400 input");
  equal(BI.stage_rows[8].ready,FIXED.SR,"true final4400 READY");
  function roster(pins){
    const map=new Map();
    for(const pin of pins){validPin(pin);if(map.has(pin.path))equal(map.get(pin.path),pin,"one complete pin per path "+pin.path);else map.set(pin.path,pin);}
    return [...map.keys()].sort().map(path=>map.get(path));
  }
  function stats(value,files){value.files=roster(files);value.file_count=value.files.length;value.python_count=value.files.filter(p=>p.path.endsWith(".py")).length;value.full_file_bytes=value.files.reduce((s,p)=>s+p.bytes,0);require(Number.isSafeInteger(value.full_file_bytes),"exact bytes sum");}
  function verifyRoster(value){
    equal(value.files,roster(value.files),"sorted conflict-free complete file roster");
    require(value.file_count===value.files.length&&value.python_count===value.files.filter(p=>p.path.endsWith(".py")).length&&value.full_file_bytes===value.files.reduce((s,p)=>s+p.bytes,0),"complete runtime statistics");
  }
  verifyRoster(BI);
  const oldBatchMap=new Map(obj.BI.files.map(p=>[p.path,p]));
  const newBatchMap=new Map(BI.files.map(p=>[p.path,p]));
  const removed=obj.BI.files.filter(p=>!newBatchMap.has(p.path));
  const added=BI.files.filter(p=>!oldBatchMap.has(p.path));
  equal(removed,[FIXED.B],"only previous Batch runtime path exits");
  equal(roster(added),roster([upstream.Batch,upstream.CFG,upstream.Pool]),"only actual Batch and two helpers enter");
  for(const p of obj.BI.files.filter(p=>newBatchMap.has(p.path)))equal(newBatchMap.get(p.path),p,"all retained Batch paths preserve full identity");
  const unitPath="continuation/main64_source_batch_aggregate_parse_reuse_v1/exact_unit_parse.py";
  equal(oldBatchMap.get(unitPath),newBatchMap.get(unitPath),"original unit/aggregate implementation unchanged");
  const edits={}, outputs={};
  function count(raw,part){return part.length?raw.split(part).length-1:0;}
  function change(role,raw,label,before,after,n=1){
    require(before!==after&&count(raw,before)===n,"exact source replacement count "+role+" "+label);
    const out=raw.split(before).join(after);
    require(count(out,after)===n,"unambiguous inverse literal "+role+" "+label);
    (edits[role]??=[]).push({label,before,after,count:n});
    return out;
  }
  function changeLine(role,raw,name,value){
    const lines=raw.split("\n").filter(x=>x.startsWith(name+" = "));
    require(lines.length===1,"one fixed assignment "+name);
    const old=JSON.parse(lines[0].slice(name.length+3));
    const next=name+" = "+JSON.stringify(value);
    return change(role,raw,name,lines[0],next);
  }
  function finish(role,path,raw){
    let inverse=raw;for(const e of [...(edits[role]||[])].reverse()){
      require(count(inverse,e.after)===e.count,"whole inverse multiplicity "+role);
      inverse=inverse.split(e.after).join(e.before);
    }
    require(inverse===raws[role],"full original byte inverse "+role);
    const pin={path,...H.identity(raw)};validPin(pin);outputs[role]={pin,raw};return pin;
  }
  function definitions(raw){
    const matches=[...raw.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];
    return matches.map((m,i)=>({name:m[1],body:raw.slice(m.index,matches[i+1]?.index??raw.length)}));
  }
  function unchangedBodies(role){
    const old=definitions(raws[role]),after=definitions(outputs[role].raw);
    require(old.length===after.length,"same complete definition count "+role);
    return old.map((v,i)=>{require(v.name===after[i].name&&v.body===after[i].body,"whole unchanged definition "+role+"."+v.name);return {name:v.name,identity:H.identity(v.body)};});
  }
  const oldMI=obj.MI, newMI=copy(oldMI);
  const newBatch={program:upstream.Batch,input:upstream.BI};
  let m=raws.M;
  m=change("M",m,"fixed materializer path",'PREFIX = "'+FIXED.M.path.slice(0,-"/materialize_source.py".length)+'"','PREFIX = "'+PREFIX+'observing-source-v1"');
  m=change("M",m,"complete Batch roles","BATCH = "+JSON.stringify(oldMI.batch,null,4),"BATCH = "+JSON.stringify(newBatch,null,4));
  const mp=finish("M",PREFIX+"observing-source-v1/materialize_source.py",m);
  newMI.program=mp;newMI.batch=newBatch;
  stats(newMI,[...obj.OriginalMI.files,...BI.files,...Object.values(newMI.fixed),...Object.values(newMI.batch),...Object.values(newMI.final_source),newMI.original_object_input,newMI.program]);
  const inputs={};
  function finishInput(role,path,value,allowed){
    verifyRoster(value);
    require(json(obj[role])===raws[role],"complete original JSON serializer "+role);
    equal(Object.keys(value),Object.keys(obj[role]),"exact JSON field order and set "+role);
    const delta=Object.keys(value).filter(k=>canonical(value[k])!==canonical(obj[role][k]));
    equal([...delta].sort(),[...allowed].sort(),"only exact authorized JSON fields "+role);
    const patches=delta.map(key=>({key,before:obj[role][key],after:value[key]}));
    const raw=json(value), inverse=copy(value);
    for(const p of [...patches].reverse()){equal(inverse[p.key],p.after,"input inverse value "+role);inverse[p.key]=p.before;}
    require(json(inverse)===raws[role],"complete JSON byte inverse "+role);
    const pin={path,...H.identity(raw)};validPin(pin);outputs[role]={pin,raw};inputs[role]={patches,serializer:"JSON.stringify(value,null,2)+LF",unchanged_fields:Object.keys(value).filter(k=>!delta.includes(k))};return pin;
  }
  const mip=finishInput("MI",PREFIX+"observing-source-v1/input.json",newMI,["program","batch","files","file_count","python_count","full_file_bytes"]);
  const newQI=copy(obj.QI);newQI.materializer=mp;newQI.materializer_input=mip;newQI.source_batch_program=upstream.Batch;newQI.source_batch_input=upstream.BI;
  let q=raws.Q;
  q=change("Q",q,"fixed Q path",'PREFIX = "'+FIXED.Q.path.slice(0,-"qualify_two_cold.py".length)+'"','PREFIX = "'+PREFIX+'cold-source-adapter-v1/"');
  for(const [name,value]of [["MATERIALIZER",mp],["MATERIALIZER_INPUT",mip],["SOURCE_BATCH",upstream.Batch],["SOURCE_BATCH_INPUT",upstream.BI]])q=changeLine("Q",q,name,value);
  const qp=finish("Q",PREFIX+"cold-source-adapter-v1/qualify_two_cold.py",q);newQI.program=qp;
  const extraKeys=["previous_observing_program","previous_observing_input","source_batch_program","source_batch_input","final_source_program","final_source_input","final_source_derivation","final_source_ready"];
  stats(newQI,[...obj.OriginalQI.files,...newMI.files,...BI.files,...obj.FI.files,...extraKeys.map(k=>newQI[k]),mp,mip,qp]);
  const qip=finishInput("QI",PREFIX+"cold-source-adapter-v1/input.json",newQI,["program","materializer","materializer_input","source_batch_program","source_batch_input","files","file_count","python_count","full_file_bytes"]);
  for(const role of ["Outer","PF"]){
    let raw=raws[role];
    const file=role==="Outer"?"workflow.py":"preflight.py";
    raw=change(role,raw,"fixed outer component path",'PREFIX = "'+FIXED[role].path.slice(0,-file.length)+'"','PREFIX = "'+PREFIX+'outer-source-adapter-v1/"');
    raw=changeLine(role,raw,"COLD",qp);
    raw=changeLine(role,raw,"COLD_INPUT",qip);
    finish(role,PREFIX+"outer-source-adapter-v1/"+file,raw);
  }
  require(outputs.Outer.raw.includes('admission["profile"] == "main64-bn-nll-gather-affine-observing-source-v1"'),"actual corrected M profile gate remains");
  require(!outputs.Outer.raw.includes('admission["profile"] == "main64-shared-ua-observing-source-v1"'),"old erroneous profile is absent");
  const newW=copy(obj.W);
  newW.programs.cold=qp;newW.programs.workflow=outputs.Outer.pin;newW.programs.preflight=outputs.PF.pin;newW.inputs.cold=qip;
  stats(newW,[...obj.OriginalW.files,...newQI.files,newW.previous_observing_workflow,newW.previous_observing_preflight,newW.previous_observing_workflow_input,...Object.values(newW.programs),qip]);
  const wp=finishInput("W",PREFIX+"outer-source-adapter-v1/workflow-input.json",newW,["programs","inputs","files","file_count","python_count","full_file_bytes"]);
  const bodyProof={};for(const role of ["M","Q","Outer","PF"])bodyProof[role]=unchangedBodies(role);
  const sourceKeys=["source82_before","source82_after","client14","source_runtime","manifest_runtime","final_census","final_census_paths","original14_limits","compiler","linker","retained_files","retained_commit","retained_tree","qualification"];
  for(const key of sourceKeys)equal(newMI[key],oldMI[key],"whole M authority unchanged "+key);
  equal(newMI.source82_before,obj.FI.source82,"actual final source82");equal(newMI.client14,obj.FI.client14,"actual14 clients");
  equal(newMI.original_object_input,FIXED.OI,"original object input unchanged");equal(obj.OI.source82,obj.FI.source82,"OI true final authority");
  equal(obj.OI.source_input,FIXED.FI,"OI true final I");equal(obj.OI.source_derivation,FIXED.SD,"OI true final D");equal(obj.OI.source_ready,FIXED.SR,"OI true final READY");
  equal(newMI.final_census,obj.SD.after_counts,"actual D census");equal(newMI.final_census,obj.SR.after_counts,"actual READY census");
  for(const key of ["budget","build_scope","limits","unchanged_original_objects","qualification","compiler","linker","retained_files"])equal(newQI[key],obj.QI[key],"whole Q gate unchanged "+key);
  for(const key of ["budget","build_scope","emission_roles","priority_roles","required_success_whole_roles","actual_context","source_provider","source_runtime","retained_files","retained_commit","retained_tree","qualification","post_capture","component_derivation"])equal(newW[key],obj.W[key],"whole outer gate unchanged "+key);
  equal(newW.budget,newQI.budget,"same Q and outer budget");equal(newW.build_scope,newQI.build_scope,"same source census scope");
  require(newW.emission_roles.length===536&&newW.priority_roles.length===209&&newW.required_success_whole_roles.length===25&&newW.console_bytes===2097152,"all exact evidence gates");
  require(newW.retained_files.length===68&&newQI.limits&&Object.keys(newQI.limits).length===14&&newQI.budget.phase_count===16&&newQI.budget.additional_final_SOURCE_batch_run_seconds===600&&newQI.budget.builder_seconds_each===330&&newQI.budget.tool_seconds_each===120,"all original limit domains");
  const checkout=w=>[...new Set([...w.files.map(p=>p.path),w===newW?wp.path:FIXED.W.path,FIXED.YAML.path])].sort();
  const oldPaths=checkout(obj.W),newPaths=checkout(newW);
  require(oldPaths.length===obj.W.files.length+2&&newPaths.length===newW.files.length+2,"self and W exact checkout coverage");
  let yaml=raws.YAML;
  const push=paths=>"    paths:\n"+paths.map(p=>"      - '"+p+"'").join("\n")+"\n";
  yaml=change("YAML",yaml,"complete exact trigger path list",push(oldPaths),push(newPaths));
  const sparse=paths=>"          sparse-checkout: |\n"+paths.map(p=>"            "+p).join("\n")+"\n";
  yaml=change("YAML",yaml,"complete current checkout path list",sparse(oldPaths),sparse(newPaths));
  const indent=raw=>raw.trimEnd().split("\n").map(s=>"          "+s).join("\n")+"\n";
  const heredoc=(raw)=>"<<'MAIN4396_PREFLIGHT'\n"+indent(raw)+"          MAIN4396_PREFLIGHT\n";
  yaml=change("YAML",yaml,"whole inline actual preflight",heredoc(raws.PF),heredoc(outputs.PF.raw));
  const oldPre='            "$PWD" "$PWD/'+FIXED.W.path+'" "'+FIXED.W.sha256+'" "$MAIN4396_COLD_SCOPE" \\\n';
  const newPre='            "$PWD" "$PWD/'+wp.path+'" "'+wp.sha256+'" "$MAIN4396_COLD_SCOPE" \\\n';
  yaml=change("YAML",yaml,"preflight exact input argv",oldPre,newPre);
  for(const mode of ["supervise","emit"]){
    const before='            '+FIXED.Outer.path+' --mode '+mode+' \\\n            --repository "$PWD" \\\n            --input "$PWD/'+FIXED.W.path+'" \\\n            --input-sha256 "'+FIXED.W.sha256+'" --scope "$MAIN4396_COLD_SCOPE" \\\n';
    const after='            '+outputs.Outer.pin.path+' --mode '+mode+' \\\n            --repository "$PWD" \\\n            --input "$PWD/'+wp.path+'" \\\n            --input-sha256 "'+wp.sha256+'" --scope "$MAIN4396_COLD_SCOPE" \\\n';
    yaml=change("YAML",yaml,"exact "+mode+" command arguments",before,after);
  }
  finish("YAML",FIXED.YAML.path,yaml);
  const start=yaml.indexOf("<<'MAIN4396_PREFLIGHT'\n")+"<<'MAIN4396_PREFLIGHT'\n".length,end=yaml.indexOf("          MAIN4396_PREFLIGHT\n",start);
  require(start>0&&end>start,"real quoted heredoc bounds");
  const inline=yaml.slice(start,end).split("\n").filter((_,i,a)=>i<a.length-1).map(s=>{require(s.startsWith("          "),"inline Python indentation");return s.slice(10);}).join("\n")+"\n";
  require(inline===outputs.PF.raw,"entire inline PF equals actual pin");
  require(yaml.split('name:')[0]===raws.YAML.split('name:')[0]&&yaml.split("\n")[0]===raws.YAML.split("\n")[0],"actual workflow display name preserved");
  require(yaml.includes("    timeout-minutes: 249\n")&&yaml.includes("        timeout-minutes: 211\n")&&yaml.includes("  cancel-in-progress: false\n"),"original job, stage and concurrency bytes");
  require(yaml.includes('group: hia-main64-final-source-two-cold-${{ github.ref }}-${{ github.sha }}'),"existing commit-separated concurrency");
  const runtimeDelta={};
  for(const role of ["MI","QI","W"]){const before=new Map(obj[role].files.map(p=>[p.path,p])),afterObj=role==="MI"?newMI:role==="QI"?newQI:newW,after=new Map(afterObj.files.map(p=>[p.path,p]));runtimeDelta[role]={removed:obj[role].files.filter(p=>!after.has(p.path)),added:afterObj.files.filter(p=>!before.has(p.path)),changed:afterObj.files.filter(p=>before.has(p.path)&&canonical(before.get(p.path))!==canonical(p)),retained:afterObj.files.filter(p=>before.has(p.path)&&canonical(before.get(p.path))===canonical(p)).length,files:afterObj.file_count,python:afterObj.python_count,bytes:afterObj.full_file_bytes};require(runtimeDelta[role].changed.length===0,"no silent identity change at retained path "+role);}
  const derivation={
    schema:"heptatorch.main64-bn-nll-gather-affine.cfg-reuse-cascade.v1",
    status:"COMPLETE_SMALL_SOURCE_BINDING_ONLY_ACTUAL_EXECUTION_PENDING",
    namespace:PREFIX,before:FIXED,upstream,after:Object.fromEntries(Object.entries(outputs).map(([k,v])=>[k,v.pin])),
    program_and_YAML_literal_edits:edits,input_top_level_edits:inputs,complete_original_function_bodies:bodyProof,
    runtime_delta:runtimeDelta,checkout:{current:newPaths,retained:newW.retained_files,retained_commit:newW.retained_commit,retained_tree:newW.retained_tree},
    actual_source:{profile:obj.FI.profile,program:obj.FI.program,input:FIXED.FI,derivation:FIXED.SD,ready:FIXED.SR,census:obj.SD.after_counts,object_domain:newQI.unchanged_original_objects},
    preserved:{all_original14_limits:newQI.limits,budget:newW.budget,emission_roles:newW.emission_roles,priority_roles:newW.priority_roles,required_success_whole_roles:newW.required_success_whole_roles,console_bytes:newW.console_bytes,
      source_stages:BI.stage_rows,history_parent:"shared-ua-entry-4397-history",final_stage_index:8,external_stage_count:9,phase_count:16,
      M_profile:oldMI.profile,SOURCE_profile:obj.FI.profile,profile_repair_preserved:true,
      independently_recomputed_batch_report:true,policy_comparison_source:"The current bound Batch.read_source/checked_read results; no old policy literal occurs in M/Q/Outer/PF.",
      first_admission_write_effective_bytes:33554432,complete_report_limit_bytes:67108864},
    qualification:{Python_executed:false,SOURCE_executed:false,parser_executed:false,cold_build_executed:false,native_executed:false,actual_runtime_fit_claimed:false,heap_bound_claimed:false,logs_or_artifacts_fetched:false,refs_written:false},
    checks,whole_small_reads:reads
  };
  return {outputs,derivation,checks,read_pins:reads};
}
