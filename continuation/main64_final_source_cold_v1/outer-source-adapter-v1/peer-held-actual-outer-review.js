return async function reviewActualFinalOuterAndWorkflow(IO,H) {
"use strict";
const READS = [
  {
    "role": "program",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/workflow.py",
      "blob_sha": "e05cc3d9d17113015b596d49b46fbae5711f6e29",
      "bytes": 43416,
      "sha256": "563c7cd74cd6ffb237a24bafc16671b4616b62a174668448b66d9b98e4a5d900"
    }
  },
  {
    "role": "preflight",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/preflight.py",
      "blob_sha": "3fc5fde97f54e6109542377ab410fba294888d43",
      "bytes": 17882,
      "sha256": "ff0d377a7d0b3f484abb7bb4783fab12dd024a24355259b306b13da61d572130"
    }
  },
  {
    "role": "input",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/workflow-input.json",
      "blob_sha": "ce40f9e37944883156245feaf2baf07e26260354",
      "bytes": 361258,
      "sha256": "0270dd4039d21a74cb965ddab719157ccf795d25a1bbbc9041570ae65fcdadf7"
    }
  },
  {
    "role": "derivation",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/complete-binding-derivation.json",
      "blob_sha": "901391b20648f3b2402e0f988b19ef595c3d6561",
      "bytes": 788878,
      "sha256": "05559b8f122091fd43d6f11fc546ccad42a6d02f082203ff4f0d255e06b6ae19"
    }
  },
  {
    "role": "draft_program",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/workflow.py",
      "blob_sha": "c363b369ce345fe0873322dd2ba0b023c4d859b9",
      "bytes": 42831,
      "sha256": "1ed29d8a30511d8f5af4367588f3fe50e51aeb045d65025f2f4338b0967ff9bb"
    }
  },
  {
    "role": "draft_preflight",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/draft-interface-v1/preflight.py",
      "blob_sha": "6139af77e1399e855497136bba918bad0c7ee347",
      "bytes": 17223,
      "sha256": "1a4afaff2775d8071c57027f0e741973bd8b1c315a4b08999508a6cf259baa9c"
    }
  },
  {
    "role": "old_input",
    "pin": {
      "path": "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/workflow-input.json",
      "blob_sha": "4f2ba1b204df12059fc35784fbf2ef89c3d8d584",
      "bytes": 230349,
      "sha256": "4c1c9ce54fc1dd3a4c4094ead1677c0a7a2f4af2f2a07cc963315c572eb317b1"
    }
  },
  {
    "role": "cold",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/qualify_two_cold.py",
      "blob_sha": "d68333cca75dca1a33dc67edc41a172697230fef",
      "bytes": 50659,
      "sha256": "ad9312836763abbda631807406b0edd661a52806337995dff68c07b8aa2dd8bf"
    }
  },
  {
    "role": "cold_input",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/cold-source-adapter-v1/input.json",
      "blob_sha": "ca4aa5f59735740f7641d2c3afa24505ca75b824",
      "bytes": 289043,
      "sha256": "9da04a18fcae5b9fd68eff36e0c15b94b74ff214c591fe4b311a5fff73f81bc2"
    }
  },
  {
    "role": "materializer",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/observing-source-v1/materialize_source.py",
      "blob_sha": "c11d9f97579ee53789717ac360c0e7461986672c",
      "bytes": 37193,
      "sha256": "a8e4c4b1579ccb608d33aa490aec8748a47b60a243b0124f2ab2e1247c381e29"
    }
  },
  {
    "role": "materializer_input",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/observing-source-v1/input.json",
      "blob_sha": "3c600bd7ec91c3ee021a8f04b451f88cdd3d5f6b",
      "bytes": 312426,
      "sha256": "a591807abab361daa1bdd022a6f16ae31991daec48eef9dbe8d19d8ebc27e608"
    }
  },
  {
    "role": "utility",
    "pin": {
      "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
      "bytes": 82855,
      "path": "continuation/integrated_root_seed_profile_v1/build.py",
      "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
    }
  },
  {
    "role": "parent_supervisor",
    "pin": {
      "blob_sha": "d975e931c43657e1a88d7eb772d8b8f7d3ab5e9a",
      "bytes": 12929,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/parent_supervisor.py",
      "sha256": "c8c2898edae55f2aeb98a254129e4aedfb03cd579775816165904ac74d6be684"
    }
  },
  {
    "role": "supervisor",
    "pin": {
      "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
      "bytes": 9586,
      "path": "tests/current_runtime_process.py",
      "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    }
  },
  {
    "role": "emitter",
    "pin": {
      "blob_sha": "64e56fb15d933d104233e480540e03350797e108",
      "bytes": 17618,
      "path": "continuation/main_f32_current86_conv_pair_v1/cold-workflow-v1/whole-file-gzip-emission-v1/emit_outputs.py",
      "sha256": "f298954b43c1dec8d88f64101bfaa876bd1414e794829682803e674707e7fbac"
    }
  },
  {
    "role": "batch",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/batch_source.py",
      "blob_sha": "9b9442a2cf6abc11699e56af0a0a5b2dc1c14e36",
      "bytes": 26346,
      "sha256": "3b8611e4d9d0444b8b260d36f1a91cf353ce8071effe4fb9e5e94327bbb926aa"
    }
  },
  {
    "role": "batch_input",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/source-cascade-v1/input.json",
      "blob_sha": "fd69170cb6c7f1fe0836f079904e04a2698e4972",
      "bytes": 249076,
      "sha256": "7fc501574426f347ea87e49401aa727f9401edb5b548ac9e54f8d1ce4a4da7c4"
    }
  },
  {
    "role": "ready",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/outer-source-adapter-v1/READY-bound-interface.json",
      "blob_sha": "0f9d4deb68045eb8baf4c292a5e5481f81af6714",
      "bytes": 305883,
      "sha256": "7f71da5d2a2aa54841ccd9fec4c6a49bec0eaacfca3fc5de547bb1308e455b5e"
    }
  },
  {
    "role": "workflow",
    "pin": {
      "path": ".github/workflows/hia-main4396-observing-source-two-cold.yml",
      "blob_sha": "1553c6b48098277c0f3ae25afb999b0fdb5902f6",
      "bytes": 214124,
      "sha256": "2a01b1ce4e866361a7ea29f6a8832d71a3521991647192af512862282d2dfda8"
    }
  },
  {
    "role": "workflow_derivation",
    "pin": {
      "path": "continuation/main64_final_source_cold_v1/actual-workflow-v1/complete-workflow-derivation.json",
      "blob_sha": "0d9ce61f42520dd8ff2507329808a291b9b4e561",
      "bytes": 402222,
      "sha256": "c6498be4a55c733aa98a6086d616b6d73f50275d384b824cdfb30b0591865c6b"
    }
  },
  {
    "role": "old_workflow",
    "pin": {
      "path": ".github/workflows/hia-main4396-observing-source-two-cold.yml",
      "blob_sha": "13a8186a82e68d1c3519760326a2a2ae05517ee4",
      "bytes": 110970,
      "sha256": "b9c352465ca9885352b9f86b30b4ed6d3d003830d577123bfb9d0d9aa71546d5"
    }
  }
];
let checks=0;
const need=(ok,message)=>{checks++;if(!ok)throw new Error("Actual outer limited peer: "+message);};
const sorted=v=>v&&typeof v==="object"?(Array.isArray(v)?v.map(sorted):Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])]))):v;
const equal=(a,b,message)=>need(JSON.stringify(sorted(a))===JSON.stringify(sorted(b)),message);
const encode=v=>JSON.stringify(v,null,2)+"\n";
const raw={},pins={},identities=[];
for(let at=0;at<READS.length;at+=4){
 const batch=READS.slice(at,at+4);
 const results=await Promise.allSettled(batch.map(x=>IO.read(x.pin)));
 for(let i=0;i<batch.length;i++){
  const row=batch[i],result=results[i];
  need(result.status==="fulfilled","whole read "+row.role);
  const body=result.value;need(typeof body==="string","whole UTF8 "+row.role);
  equal(H.identity(body),{blob_sha:row.pin.blob_sha,bytes:row.pin.bytes,sha256:row.pin.sha256},"whole three identities "+row.role);
  need(!Object.hasOwn(raw,row.role),"unique selected role");raw[row.role]=body;pins[row.role]=row.pin;
  identities.push({role:row.role,...row.pin});
 }
}
function json(role){
 const body=raw[role],stripped=body.replace(/"(?:\\.|[^"\\])*"/g,'""');
 for(const m of stripped.matchAll(/-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/g))
  if(/^-?\d+$/.test(m[0]))need(Number.isSafeInteger(Number(m[0])),"exact JSON integer token "+role);
 return JSON.parse(body);
}
function definitions(body){
 const matches=[...body.matchAll(/^def ([A-Za-z_]\w*)\(/gm)],out={};
 for(let i=0;i<matches.length;i++){
  const end=i+1<matches.length?matches[i+1].index:body.indexOf("\nif __name__",matches[i].index);
  need(!Object.hasOwn(out,matches[i][1]),"unique top-level Python definition");
  out[matches[i][1]]=body.slice(matches[i].index,end<0?body.length:end).trimEnd()+"\n";
 }
 return out;
}
function assigned(body,name){
 const token="\n"+name+" = ",start=body.indexOf(token);
 need(start>=0&&body.indexOf(token,start+1)<0,"single assigned literal "+name);
 let at=start+token.length,quote=false,escape=false,depth=0,end=at;
 for(;end<body.length;end++){
  const c=body[end];
  if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quote=false;continue;}
  if(c==='"'){quote=true;continue;}
  if(c==="{"||c==="[")depth++;if(c==="}"||c==="]")depth--;
  if((c==="\n"&&depth===0)||(depth===0&&(c==="}"||c==="]"))){if(c!=="\n")end++;break;}
 }
 return JSON.parse(body.slice(at,end));
}
function contains(body,fragment,message){need(body.includes(fragment),message);}

const I=json("input"),OLD=json("old_input"),QI=json("cold_input"),MI=json("materializer_input"),BI=json("batch_input"),D=json("derivation"),YD=json("workflow_derivation"),READY=json("ready");
const pd=definitions(raw.program),fd=definitions(raw.preflight),qd=definitions(raw.cold),md=definitions(raw.materializer),bd=definitions(raw.batch),ed=definitions(raw.emitter),od=definitions(raw.parent_supervisor),sd=definitions(raw.supervisor);
const programProof=[];
for(const [index,role,prior,count]of [[0,"program","draft_program",15],[1,"preflight","draft_preflight",8]]){
 const route=D.complete_program_derivations[index];equal(route.before,pins[prior],"exact before program pin");equal(route.after,pins[role],"exact after program pin");
 equal(route.before_utf8,raw[prior],"whole before program");equal(route.after_utf8,raw[role],"whole after program");equal(route.literal_replacements.length,6,"six complete literal changes");
 let body=raw[prior];for(const op of route.literal_replacements){need(body.split(op.before).length===2,"unique forward program literal "+op.role);body=body.replace(op.before,op.after);}
 equal(body,raw[role],"whole program forward");
 for(const op of [...route.literal_replacements].reverse()){need(body.split(op.after).length===2,"unique reverse program literal "+op.role);body=body.replace(op.after,op.before);}
 equal(body,raw[prior],"whole program inverse");
 const before=definitions(raw[prior]),after=definitions(raw[role]);equal(Object.keys(after).length,count,"complete definition count");equal(after,before,"all complete function definitions unchanged");
 programProof.push({role,before:pins[prior],after:pins[role],literal_changes:6,complete_unchanged_definitions:Object.entries(after).map(([name,body])=>({name,...H.identity(body)}))});
}
const fixed={SOURCE_PROFILE:QI.profile,COLD:pins.cold,COLD_INPUT:pins.cold_input,EXECUTION_STEP_MINUTES:211,JOB_MINUTES:249};
for(const [name,value]of Object.entries(fixed)){equal(assigned(raw.program,name),value,"actual controller "+name);equal(assigned(raw.preflight,name),value,"actual preflight "+name);}
for(const name of ["PREFIX","SCHEMA","PHASE_SECONDS","CONTROLLER_SECONDS","ORIGINAL_WORKFLOW","ORIGINAL_PREFLIGHT","ORIGINAL_WORKFLOW_INPUT","ADDED_ROLES","ADDED_PRIORITIES","ADDED_REQUIRED"])equal(assigned(raw.program,name),assigned(raw.preflight,name),"P/PF exact common constant "+name);
equal(READY.controller,pins.program,"READY controller");equal(READY.preflight,pins.preflight,"READY preflight");equal(READY.input,pins.input,"READY W");equal(READY.derivation,pins.derivation,"READY D");
const stages=BI.stage_rows.map(x=>x.name);
equal(stages,["remaining","parameters","pool","dropout","gather","pure-shrink","batchnorm","closed-round"],"actual eight batch stages");
const added=[],priorities=[],required=[];
for(const label of ["source-batch","source-batch-read"]){
 for(const name of ["runner.json","runner.stdout","runner.stderr","supervisor-mirror.stdout"])added.push({path:"build/processes/"+label+"/"+name,role:"build-"+label+"-"+name.replaceAll(".","-")});
 priorities.push("build-"+label+"-runner-stderr","build-"+label+"-runner-json");required.push("build-"+label+"-runner-json");
}
for(const name of ["source-cascade",...stages]){
 added.push({path:"build/"+name+"/REPORT.json",role:name+"-complete-source-report"},{path:"build/"+name+"/FAILURE.json",role:name+"-source-failure"});
 priorities.push(name+"-source-failure");
}
for(const label of ["source-batch","source-batch-read"])priorities.push("build-"+label+"-runner-stdout","build-"+label+"-supervisor-mirror-stdout");
for(const name of ["source-cascade",...stages])priorities.push(name+"-complete-source-report");
equal(added,assigned(raw.program,"ADDED_ROLES"),"independently generated added role paths");equal(priorities,assigned(raw.program,"ADDED_PRIORITIES"),"independently generated priority order");equal(required,assigned(raw.program,"ADDED_REQUIRED"),"two new complete success roles");


const expected=JSON.parse(raw.old_input);
expected.schema=assigned(raw.program,"SCHEMA");expected.profile=fixed.SOURCE_PROFILE;
expected.programs.cold=pins.cold;expected.programs.workflow=pins.program;expected.programs.preflight=pins.preflight;expected.inputs.cold=pins.cold_input;
expected.phase_seconds=assigned(raw.program,"PHASE_SECONDS");expected.controller_seconds=assigned(raw.program,"CONTROLLER_SECONDS");
expected.execution_step_minutes=211;expected.job_minutes=249;expected.budget=QI.budget;expected.build_scope=QI.build_scope;
expected.source_provider=QI.final_source_ready;expected.source_runtime=QI.build_scope.runtime;
expected.emission_roles=[...OLD.emission_roles,...added];expected.priority_roles=[...OLD.priority_roles,...priorities];expected.required_success_whole_roles=[...OLD.required_success_whole_roles,...required];expected.role_count=expected.emission_roles.length;
expected.previous_observing_workflow=assigned(raw.program,"ORIGINAL_WORKFLOW");expected.previous_observing_preflight=assigned(raw.program,"ORIGINAL_PREFLIGHT");expected.previous_observing_workflow_input=pins.old_input;
const union=new Map();
for(const pin of [...OLD.files,...QI.files,expected.previous_observing_workflow,expected.previous_observing_preflight,pins.old_input,...Object.values(expected.programs),pins.cold_input]){
 need(typeof pin.path==="string"&&/^[A-Za-z0-9_.\/-]+$/.test(pin.path),"plain fixed runtime path");need(/^[a-f0-9]{40}$/.test(pin.blob_sha)&&/^[a-f0-9]{64}$/.test(pin.sha256)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0,"three complete descriptor identities");
 if(union.has(pin.path))equal(pin,union.get(pin.path),"shared path exact identity");union.set(pin.path,pin);
}
expected.files=[...union.keys()].sort().map(path=>union.get(path));expected.file_count=expected.files.length;expected.python_count=expected.files.filter(x=>x.path.endsWith(".py")).length;expected.full_file_bytes=expected.files.reduce((n,x)=>n+x.bytes,0);
equal(expected,I,"independently regenerated complete W value");equal(encode(expected),raw.input,"independently regenerated W whole bytes");
equal([I.file_count,I.python_count,I.full_file_bytes],[872,137,99664293],"entire runtime descriptor census");
for(const pin of OLD.files)equal(union.get(pin.path),pin,"preserved complete original descriptor");
for(const pin of QI.files)equal(union.get(pin.path),pin,"preserved complete Q descriptor");
need(!union.has(pins.input.path),"W self-hash absent from W runtime");
equal(I.retained_files,OLD.retained_files,"all68 retained descriptors unchanged");equal(I.retained_files.length,68,"68 retained");
equal([I.role_count,I.priority_roles.length,I.required_success_whole_roles.length],[534,207,25],"role capacities");
equal(I.emission_roles.slice(0,508),OLD.emission_roles,"508 original ordered roles");equal(I.priority_roles.slice(0,181),OLD.priority_roles,"181 original ordered priorities");equal(I.required_success_whole_roles.slice(0,23),OLD.required_success_whole_roles,"23 original ordered whole success roles");
equal(new Set(I.emission_roles.map(x=>x.role)).size,534,"all roles unique");for(const role of [...I.priority_roles,...I.required_success_whole_roles])need(I.emission_roles.some(x=>x.role===role),"declared priority/required role");
const changed=Object.keys(OLD).filter(k=>JSON.stringify(sorted(I[k]))!==JSON.stringify(sorted(OLD[k]))).sort(),newKeys=Object.keys(I).filter(k=>!Object.hasOwn(OLD,k)),unchanged=Object.keys(OLD).filter(k=>!changed.includes(k));
equal(changed,D.complete_input_derivation.changed_existing_fields,"20 changed fields");equal(newKeys,D.complete_input_derivation.added_fields,"3 added fields");equal(unchanged,D.complete_input_derivation.unchanged_fields,"10 unchanged fields");
equal(D.complete_input_derivation.before_utf8,raw.old_input,"whole W precursor");equal(D.complete_input_derivation.after_utf8,raw.input,"whole W successor");
const inverse=JSON.parse(raw.input);for(const key of changed)inverse[key]=OLD[key];for(const key of newKeys)delete inverse[key];equal(encode(inverse),raw.old_input,"entire W inverse");
for(const role of ["program","input","derivation","ready"]){equal(assigned(raw.cold,"FINAL_SOURCE_"+role.toUpperCase()),QI["final_source_"+role],"Q final source authority "+role);equal(MI.final_source[role],QI["final_source_"+role],"actual M final authority "+role);}
equal(QI.materializer,pins.materializer,"Q actual M program");equal(QI.materializer_input,pins.materializer_input,"Q actual M input");
equal(QI.source_batch_program,pins.batch,"Q actual batch program");equal(QI.source_batch_input,pins.batch_input,"Q actual batch input");
equal(MI.final_census_paths,Object.fromEntries(["functions","blocks","instructions","units","external_calls"].map(k=>[k,["after_counts",k]])),"actual census lookup paths");
equal([I.build_scope.functions,I.build_scope.blocks,I.build_scope.instructions,I.build_scope.units,I.build_scope.external_calls],[4396,44739,208818,64,24218],"final sealed descriptor counts only");
equal(I.build_scope.original_whole_unit_objects,23,"actual original equality subset descriptor");equal(I.budget,QI.budget,"all Q budget fields preserved");equal(I.build_scope,QI.build_scope,"all Q build-scope fields preserved");
const budget=I.budget;
equal([budget.phase_count,budget.run_phase_cap_sum_seconds,budget.new_run_process_envelope_seconds,budget.independent_complete_reader_seconds,budget.new_combined_parent_envelope_seconds],[16,10500,11524,600,12424],"actual phase/run/read/controller bounds");
equal(16*31,496,"all original conservative supervisor wait allocation");equal(11524-10500-496,528,"unmeasured validation/I-O margin only");equal(11524+600+300,12424,"controller explicit run-read margin");
equal([budget.outer_shell_timeout_seconds,budget.outer_shell_kill_after_seconds,budget.execution_step_margin_seconds],[12514,30,236],"outer shell and step allocations");
equal(budget.step_minutes,[10,10,1,5,211,5,5],"all seven step caps");equal(budget.step_minutes.reduce((n,x)=>n+x,0),247,"full non-job cap");equal(budget.job_minutes,249,"job cap");need(12514+30<=211*60&&247<249,"full shell and job arithmetic");
equal(I.console_bytes,2<<20,"original shared console cap");need(Math.max(...I.files.map(x=>x.bytes))<=32<<20,"declared individual files fit unchanged preflight32MiB");


equal(YD.before,pins.old_workflow,"YAML exact precursor");equal(YD.after,pins.workflow,"YAML exact final successor");equal(YD.workflow_input,pins.input,"YAML W authority");equal(YD.controller,pins.program,"YAML controller authority");equal(YD.preflight,pins.preflight,"YAML PF authority");equal(YD.literal_operations.length,9,"all9 final YAML literals");
let yaml=raw.old_workflow;
for(const op of YD.literal_operations){need(yaml.split(op.before).length===2,"unique forward YAML region "+op.label);yaml=yaml.replace(op.before,op.after);}
equal(yaml,raw.workflow,"whole YAML nine-region forward");
for(const op of [...YD.literal_operations].reverse()){need(yaml.split(op.after).length===2,"unique inverse YAML region "+op.label);yaml=yaml.replace(op.after,op.before);}
equal(yaml,raw.old_workflow,"whole original YAML recovered");
const y=raw.workflow,stepMatches=[...y.matchAll(/^      - name: (.*)$/gm)];
equal(stepMatches.length,7,"seven complete YAML steps");
const steps=stepMatches.map((m,i)=>({name:m[1],body:y.slice(m.index,stepMatches[i+1]?.index||y.length)}));
const pathBlock=y.match(/    paths:\n([\s\S]*?)  workflow_dispatch: \{\}/);need(!!pathBlock,"explicit push paths block");
const push=pathBlock[1].trimEnd().split("\n").map(l=>{const m=l.match(/^      - '([^']+)'$/);need(!!m,"literal quoted push path");return m[1];});
function sparse(step){const m=step.body.match(/          sparse-checkout: \|\n([\s\S]*)/);need(!!m,"whole sparse checkout block");return m[1].trimEnd().split("\n").map(l=>{need(/^            [A-Za-z0-9_.\/-]+$/.test(l),"plain sparse path");return l.slice(12);});}
const current=sparse(steps[0]),retained=sparse(steps[1]),expectedCurrent=[...I.files.map(x=>x.path),pins.input.path,pins.workflow.path].sort();
equal(current,expectedCurrent,"874 exact current files including YAML/W");equal(push,expectedCurrent,"push paths exact current closure");equal(YD.current_and_push_paths,expectedCurrent,"complete published checkout roster");
equal(new Set(current).size,874,"874 unique current paths");equal(retained,I.retained_files.map(x=>x.path),"all68 ordered retained paths");
contains(steps[0].body,"ref: ${{ github.sha }}","actual current head checkout");contains(steps[0].body,"path: .main4396-source-cold-current","current root");
contains(steps[1].body,"ref: "+I.retained_commit,"original detached retained commit");contains(steps[1].body,"path: .main4396-source-cold-retained","separate retained root");
for(const step of steps.slice(0,2)){contains(step.body,"persist-credentials: false","original credential policy");contains(step.body,"fetch-depth: 1","original checkout depth");contains(step.body,"sparse-checkout-cone-mode: false","literal sparse mode");}
const budgets=steps.map(x=>Number(x.body.match(/^        timeout-minutes: (\d+)$/m)?.[1]));equal(budgets,budget.step_minutes,"actual complete YAML step budgets");contains(y,"    timeout-minutes: 249\n","actual full job timeout");
contains(y,"  group: hia-main64-final-source-two-cold-${{ github.ref }}-${{ github.sha }}\n  cancel-in-progress: false\n","final separate commit concurrency group");need(!y.includes("group: hia-main4396-observing-source-two-cold-"),"old pending group's literal not reused");
contains(y,"  main4396-source-cold:\n    runs-on: ubuntu-24.04","actual original job/runner preserved");
contains(steps[2].body,'MAIN4396_COLD_SCOPE="$GITHUB_WORKSPACE/main4396-source-cold-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"',"real run-attempt scope");
contains(steps[2].body,'mkdir -- "$MAIN4396_COLD_SCOPE"',"fresh output created");
const marker="<<'MAIN4396_PREFLIGHT'\n",markerEnd="          MAIN4396_PREFLIGHT\n";
const a=steps[3].body.indexOf(marker),z=steps[3].body.indexOf(markerEnd,a+marker.length);need(a>=0&&z>a,"quoted heredoc exact boundaries");
const indented=steps[3].body.slice(a+marker.length,z),inline=indented.split("\n").slice(0,-1).map(l=>{need(l.startsWith("          "),"every heredoc line YAML indentation");return l.slice(10);}).join("\n")+"\n";
equal(inline,raw.preflight,"entire real heredoc is fixed preflight");equal(indented,YD.literal_operations[2].after,"derived whole inline region");
for(const step of [steps[3],steps[4],steps[5]]){
 contains(step.body,"working-directory: .main4396-source-cold-current","caller cwd");contains(step.body,"/usr/bin/python3.12 -I -S -B","real isolated CPython flags");contains(step.body,pins.input.path,"actual W path");contains(step.body,pins.input.sha256,"actual W SHA");contains(step.body,'"$MAIN4396_COLD_SCOPE"',"same actual output scope");contains(step.body,"status=$?\n","retains actual subprocess exit");
}
contains(steps[3].body,"timeout --signal=TERM --kill-after=30s 270s /usr/bin/python3.12 -I -S -B -","preflight original shell cap");
contains(steps[3].body,'"$PWD" "$PWD/'+pins.input.path+'" "'+pins.input.sha256+'" "$MAIN4396_COLD_SCOPE"',"preflight exact four positionals");
for(const [index,mode,seconds]of [[4,"supervise",12514],[5,"emit",270]]){
 contains(steps[index].body,"timeout --signal=TERM --kill-after=30s "+seconds+"s","actual shell cap "+mode);contains(steps[index].body,pins.program.path+" --mode "+mode,"actual controller mode "+mode);
 for(const arg of ["--repository","--input","--input-sha256","--scope"])contains(steps[index].body,arg,"all actual controller CLI names "+mode+"/"+arg);
}
contains(steps[4].body,'> "$MAIN4396_COLD_SCOPE/workflow.stdout" 2> "$MAIN4396_COLD_SCOPE/workflow.stderr"',"whole controller streams");
contains(steps[5].body,"always() && steps.current.outcome == 'success' && env.MAIN4396_COLD_SCOPE != ''","always evidence emission condition");
contains(steps[6].body,"always() && env.MAIN4396_COLD_SCOPE != ''","always artifact retention condition");contains(steps[6].body,"include-hidden-files: true","all original evidence files retained");


const interfaces=[];
function verifyFragments(role,name,fragments,description){
 const body=(role==="program"?pd:role==="preflight"?fd:role==="cold"?qd:role==="materializer"?md:role==="batch"?bd:role==="emitter"?ed:role==="parent_supervisor"?od:sd)[name];
 need(typeof body==="string","complete interface body "+role+"/"+name);for(const f of fragments)contains(body,f,role+"/"+name+" actual interface");
 interfaces.push({role,function:name,...H.identity(body),description});
}
verifyFragments("program","child_command",['interpreter, "-I", "-S", "-B"','"--mode", mode, "--repository", str(repository)','"--input", str(repository / COLD_INPUT["path"])','"--retained-root", str(retained), "--output", str(scope / "build")'],"Actual Q CLI uses the same retained checkout and build scope, with real isolated flags.");
verifyFragments("cold","main",['"--mode"','("repository", "input", "input-sha256", "retained-root", "output")'],"Actual Q accepts every named argument produced by the outer.");
verifyFragments("program","setup",['sys.flags.no_site == 1','sys.flags.optimize == 0','context = {key: os.environ[key] for key in FIELDS}','Path.cwd() == repository','custody.read(repository / ".git/HEAD")','custody.read(scope / "current-job.json")','return repository, retained, scope, P, S, O, W, I, custody, bodies, context, str(interpreter)'],"Twelve-slot parent state preserves real11-field GitHub context, checkout HEAD, exact cwd and scope.");
verifyFragments("preflight","main",['need(len(sys.argv) == 5','sys.flags.no_site and sys.dont_write_bytecode','context = {key: os.environ[key] for key in CONTEXT}','save(scope / "current-job.json", context)','raw, fact = read_complete(input_path, 1 << 20)','compile(body, str(repository / relative), "exec", dont_inherit=True, optimize=0)'],"The real heredoc receives exactly four positionals, establishes the same job record and compiles all declared Python files.");
verifyFragments("program","run_workflow",['for phase in ("run", "read"):','P.run_process(P.api(), custody, S, child_command(state, phase)','W["phase_seconds"][phase]','repository, {0,1}, False)','reports.append(complete_result(state, phase))','P.same(reports[0], reports[1])','P.put_report(scope / "workflow-report.json", report)'],"Both complete stopped results are independently read and equal; failure phase/traceback and all supervisor evidence remain.");
verifyFragments("program","supervise_workflow",['O.execute(argv, directory, CONTROLLER_SECONDS, cwd=repository,','mirror_stderr=False, mirror_stdout=False)','P.stopped(P.api(), custody, O, directory, argv, CONTROLLER_SECONDS,','returned, {0,1}, False)','limit=64 << 20','P.put_report(scope / "workflow-summary.json", result)'],"Execute and stopped validation use the same actual12424-second budget; the full parent report is retained.");
verifyFragments("parent_supervisor","execute",['def execute(command, directory, timeout_seconds, *, cwd,'], "Original parent execute accepts the actual positional/keyword layout.");
verifyFragments("supervisor","execute",['def execute(command, directory, timeout_seconds, *, cwd,'], "Original child execute retains its own process tree and BASE environment domain.");
verifyFragments("program","complete_result",['source["source_root"] == admission["source_root"]','str(scope / "build/observing-source/source82")','str(scope / "build/closed-round/client14")','object_admission["candidate_root"] == str(scope / "build/closed-round/source82")','admission["report"]["fact"]["identity"]','P.same(custody.files[str(admission_path)], admission["report"]["fact"])','admission_raw == P.encode(admission_value)','independent_batch_report_recomputed','return dict(report=dict(path=str(path), **P.identity(complete)), value=value)'],"The actual M fact/value shape is preserved; physical O remains on closed-round, all81other files and64units transfer explicitly, and batch independent-read success remains mandatory.");
verifyFragments("materializer","read_source",['report=dict(fact=','value='], "M returns a complete physical custody fact and whole admission value, not a flattened original identity.");
verifyFragments("program","emit_workflow",['CONTROLLER_SECONDS,','retain_failed_tool(state)','E.LIMIT == W["console_bytes"] == 2 << 20','E.emit_complete_or_index(scope, roles, sys.stdout.buffer)','raise stop_error','modes.get(role) == "complete"'], "Original stop failures remain failures; all25required roles must be complete under the unchanged single console cap.");
verifyFragments("program","seal_common_report",['limit=64 << 20','gzip.compress(raw, compresslevel=9, mtime=0)','P.put(scope / "complete-cold-report.json.gz", body)','gzip.decompress(actual) == raw','original_file_retained=True'], "Common encoding retains every original byte and identity; original put's32MiB writeback remains effective.");
verifyFragments("emitter","emit_complete_or_index",['def emit_complete_or_index(directory,roles,output):'], "The original emitter accepts the exact scope/list/output call.");
contains(raw.utility,'def put_report(',"original full put_report available");contains(raw.utility,'def put(',"original full put available");contains(raw.utility,'def read(self, path, expected=None, limit=32 << 20):',"actual default32MiB custody read");
contains(raw.utility,"REPORT_LIMIT = 64 << 20","original report64MiB");contains(raw.emitter,"LIMIT=2*1024*1024","original emitter2MiB");


const fullDefFacts={controller:Object.entries(pd).map(([name,body])=>({name,...H.identity(body)})),preflight:Object.entries(fd).map(([name,body])=>({name,...H.identity(body)}))};
return {
 schema:"heptatorch.actual-final-observing-outer-limited-peer.v1",
 status:"PASS_LIMITED_STATIC_OUTER_BINDING_AND_FINAL_YAML_REVIEW",
 reviewer_role:{agent:"native_held_review",independent_current_scope:"Actual outer and final YAML interfaces, complete input descriptors and explicit original-source transformations.",adjacent_authorship:"Reviewer authored the final observing materializer and final original-object input and earlier SOURCE components. This record is not an independent re-review of that materializer or the full ancestor SOURCE."},
 verdict:{definite_interface_blockers_found:[],actual_CPython:false,actual_shell_execution:false,actual_SOURCE:false,actual_two_cold_build:false,actual_native:false,actual_numerical:false,physical_original_object_admission:false,qualification_transferred:false,ref_written:false,workflow_activated:false,Actions_logs_or_artifacts_accessed:false},
 review:{checks,whole_selected_files:identities.length,whole_selected_bytes:identities.reduce((n,x)=>n+x.bytes,0),selected_whole_sources:identities,unsafe_integer_policy:"Each JSON integer token in these selected metadata sources must be exactly representable; no raw observed nanosecond data is parsed here."},
 fixed_execution:{controller:pins.program,preflight:pins.preflight,input:pins.input,derivation:pins.derivation,READY:pins.ready,workflow:pins.workflow,workflow_derivation:pins.workflow_derivation,workflow_predecessor:pins.old_workflow},
 complete_program_changes:programProof,
 complete_function_identities:fullDefFacts,
 complete_input_derivation:{changed_existing_fields:changed,added_fields:newKeys,unchanged_fields:unchanged,whole_forward_bytes_equal:true,whole_inverse_bytes_equal:true,runtime_descriptors:{file_count:I.file_count,python_count:I.python_count,total_bytes:I.full_file_bytes,original_outer_preserved:OLD.files.length,actual_Q_preserved:QI.files.length,retained:I.retained_files.length,maximum_file_bytes:Math.max(...I.files.map(x=>x.bytes)),all_descriptor_body_reads_claimed:false}},
 role_contract:{original:[508,181,23],appended:[26,26,2],final:[534,207,25],original_ordered_prefixes_equal:true,extra_roles:added,extra_priorities:priorities,extra_required:required,shared_console_bytes:2<<20,missing_or_index_required_remains_failure:true},
 actual_interface_checks:interfaces,
 workflow_contract:{nine_complete_literal_operations:YD.literal_operations.map(op=>({label:op.label,before_identity:H.identity(op.before),after_identity:H.identity(op.after)})),whole_forward_and_inverse:true,current_checkout_and_push_paths:current.length,retained_paths:retained.length,inline_preflight_identity:H.identity(inline),literal_job:"main4396-source-cold",current_root:".main4396-source-cold-current",retained_root:".main4396-source-cold-retained",scope:"GITHUB_WORKSPACE/main4396-source-cold-GITHUB_RUN_ID-GITHUB_RUN_ATTEMPT",concurrency_group:"hia-main64-final-source-two-cold-${{ github.ref }}-${{ github.sha }}",cancel_in_progress:false,previous_pending_group_literal_not_reused:true,step_names:steps.map(x=>x.name),step_minutes:budgets,step_sum_minutes:budgets.reduce((n,x)=>n+x,0),job_minutes:249,whole_shell_exit_stdout_stderr_and_always_retention_preserved:true,real_CPythons_isolated_site_flags:true,shell_executed_here:false,branch_path_lease_performed_here:false},
 budget:{phases:16,phase_caps_seconds:10500,run_seconds:11524,independent_read_seconds:600,controller_seconds:12424,explicit_wait_seconds:496,remaining_run_validation_IO_seconds_unmeasured:528,outer_shell_seconds:12514,outer_kill_grace_seconds:30,execution_step_seconds:12660,remaining_step_after_shell_and_grace_seconds:116,all_steps_minutes:247,job_minutes:249,actual_duration_or_IO_fit_observed:false},
 capacity:{M_first_put_writeback_bytes:32<<20,explicit_M_read_bytes:64<<20,Q_and_outer_report_bytes:64<<20,preflight_input_bytes:1<<20,preflight_declared_runtime_file_max_bytes:32<<20,preflight_report_bytes:2<<20,common_compressed_put_writeback_bytes:32<<20,emitter_body_and_shared_console_bytes:2<<20,actual_final_report_sizes_observed:false,actual_console_fit_asserted:false},
 boundaries:[
 "This one new hosted replay reads21selected complete small source/metadata files. The872 runtime entries and874 current paths are fully compared as descriptors; their complete bodies and branch-tree presence are not independently re-read.",
 "Current workflow scope, actual11-field context, real-I-S-B callers, complete parent and child stop receipts, full report facts and bytes, explicit closed-round/observing roots and original25required whole roles are checked against the actual small implementations.",
 "Both current program bodies are exactly their previously unbound versions after only six literal changes each. No old SOURCE, Q, M or other closed review entry is rerun.",
 "The final YAML1553 contains the ninth concurrency literal. Interim4ae/d0af are not accepted as final. All other original YAML bytes are recovered by the complete inverse.",
 "The528-second I/O allowance,32/64MiB actual report sizes and2MiB compressed console fit remain execution questions. No fixed data or actual success is invented.",
 "The reviewer does not re-run a compiler, linker, Python program, public Tensor case, protocol or memory population, and does not read an Actions log or artifact or alter a ref."
 ]
};
}
