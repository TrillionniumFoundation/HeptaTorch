function buildTruthSourceWorkflow(H,before,input,inputPin,emitterPin){
  const BEFORE={blob_sha:"273546f3c60031154ddf0cdb46f465fb6553e0d0",bytes:14781,sha256:"bf12c3fd462f026bbd9ca8714b065133f6f33573eaca503588727b1d1c12c70f"};
  const INPUT={path:"continuation/i64_expanded_truth_client_v1/input.json",blob_sha:"a02d572d375a0878cf0bdd0317f20780aa5d2e65",bytes:41038,sha256:"1b84b5ca698f13fccacb3483d698655655ef01700495d0f82b8e2f629fce1970"};
  const PROGRAM={path:"continuation/i64_expanded_truth_client_v1/apply_client.py",blob_sha:"e37c3f9ae6ec4ca63d40f4619e463ce7e8bf2346",bytes:26403,sha256:"d15d9a43f8e25ebcd734cf01c928531deb5a80bfc6dc9b9cc9340ad4c5d7e5ff"};
  const EMITTER={path:"continuation/i64_expanded_truth_client_v1/source-workflow-v1/emit_source.py",blob_sha:"70d234ca2084437d686cdd56fd9e30d717ec2c9d",bytes:6942,sha256:"ba6f9e279c5c88ddac6b00e2fb8d11b07638e13e41b280d7b63611719cc17225"};
  const workflow=".github/workflows/hia-i64-expanded-source.yml",eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  if(!eq(H.identity(before),BEFORE)||!eq(inputPin,INPUT)||!eq(input.program,PROGRAM)||!eq(emitterPin,EMITTER))
    throw Error("exact complete immutable workflow generation input");
  if(input.complete_input_files!==102||input.files.length!==102||input.complete_python_files!==69
      ||input.full_file_bytes!==4438445||input.schema!=="heptatorch.i64-expanded-truth-client.input.v1")
    throw Error("complete actual SOURCE closure");
  if(!eq(H.identity(JSON.stringify(input,null,2)+"\n"),{blob_sha:INPUT.blob_sha,bytes:INPUT.bytes,sha256:INPUT.sha256}))
    throw Error("whole canonical SOURCE input object");
  const paths=[...input.files.map(p=>p.path),inputPin.path,emitterPin.path,workflow].sort();
  if(paths.length!==105||new Set(paths).size!==105||paths.some(p=>!p||p.startsWith("/")||p.split("/").some(x=>!x||x===".."||x===".")||p.includes("'")))
    throw Error("exact105 safe individual checkout files");
  let raw=before;const edits=[];
  function change(a,b){if(!a||a===b||raw.split(a).length!==2)throw Error("one complete workflow edit");raw=raw.replace(a,b);edits.push({before:a,after:b,count:1});}
  change("name: Expanded I64 interfaces and empty metadata SOURCE\n","name: Expanded I64 interfaces, metadata and Tensor truth SOURCE\n");
  const ps=raw.indexOf("    paths:\n"),pe=raw.indexOf("  workflow_dispatch:",ps);
  if(ps<0||pe<=ps)throw Error("whole original push path section");
  change(raw.slice(ps,pe),"    paths:\n"+paths.map(p=>"      - '"+p+"'\n").join(""));
  const ss=raw.indexOf("          sparse-checkout: |\n"),se=raw.indexOf("      - name: Prepare a fresh retained SOURCE output",ss);
  if(ss<0||se<=ss)throw Error("whole original checkout path section");
  change(raw.slice(ss,se),"          sparse-checkout: |\n"+paths.map(p=>"            /"+p+"\n").join(""));
  const rs=raw.indexOf("      - name: Run all independent interface and repaired metadata SOURCE controls\n");
  const re=raw.indexOf("      - name: Emit complete SOURCE result and stopped streams\n",rs);
  if(rs<0||re<=rs)throw Error("whole original stopped SOURCE step");
  const oldRun=raw.slice(rs,re);let run=oldRun;
  const rows=[
    ["Run all independent interface and repaired metadata SOURCE controls","Run all interface, metadata and Tensor truth SOURCE controls",1],
    ["continuation/rankn_empty_metadata_v1/apply_client.py",PROGRAM.path,2],
    ["continuation/rankn_empty_metadata_v1/input.json",inputPin.path,2],
    ["4e4ba46dd0d5d5aab4be426acf79b24f481ebb8929ab64d70a53820d6cd3ee1b",PROGRAM.sha256,1],
    ["92b1ea7c0a18d24f4d70fa7dba7472a68557047bad28444d9f70ce01c84e831c",inputPin.sha256,2]
  ];
  for(const[a,b,n]of rows){if(run.split(a).length-1!==n)throw Error("exact SOURCE binding occurrences");run=run.split(a).join(b);}
  change(oldRun,run);
  const es=raw.indexOf("      - name: Emit complete SOURCE result and stopped streams\n"),ee=raw.indexOf("      - name: Retain all complete SOURCE files and failure evidence\n",es);
  if(es<0||ee<=es)throw Error("whole original always emitter step");
  const oldEmit=raw.slice(es,ee);let emit=oldEmit;
  const emitterBindings=[
      ["continuation/i64_expanded_public_client_v1/emit_source.py",emitterPin.path,2],
      ["512ce18f1856cde4b549e02f73785ec382411a85afa9671a7ab03a2a6cee97a7",emitterPin.sha256,1]
  ];
  for(const[a,b,n]of emitterBindings){if(emit.split(a).length-1!==n)throw Error("exact emitter binding occurrences");emit=emit.split(a).join(b);}
  change(oldEmit,emit);
  let inverse=raw;
  for(const e of [...edits].reverse()){if(inverse.split(e.after).length!==2)throw Error("unique whole workflow inverse");inverse=inverse.replace(e.after,e.before);}
  if(inverse!==before||edits.length!==5)throw Error("entire original workflow inverse");
  return{raw,edits,paths,source_binding_edits:rows,emitter_binding_edits:emitterBindings,
    current_runtime_files:102,source_input_files:1,emitter_files:1,workflow_files:1,checkout_files:105,
    SOURCE_timeout_seconds:600,kill_after_seconds:30,job_timeout_minutes:20,
    source_platform:"ubuntu-24.04-arm",new_workflow:false,actual_execution:false};
}
return buildTruthSourceWorkflow;
