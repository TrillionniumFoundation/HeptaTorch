"use strict";
const REVIEWED = {
  "PREPARE.py": {
    "bytes": 14023,
    "sha256": "f69c1076fd621092d4f0ac7e6a1e3a086aedb25cbc7f178fde78270a75d847a8",
    "sha1": "524fa763ad9e1c1e7a51759a4d28116da8cd212a",
    "git_blob_sha": "da4ed81aa1afb3cda77b320e1d54d637d99bc1d4"
  },
  "CHECK_MODEL.py": {
    "bytes": 17089,
    "sha256": "676aefe685a9d2370cd2c32f1a8c30e0c03e402fa67d8f669c5759874111ee21",
    "sha1": "3be3a4b86bada93bcc7832ae883abeefc8f37811",
    "git_blob_sha": "db942d0bf1b84edec629a2c89c6f67c56ce2f160"
  },
  "COMPILE_UNIT27.py": {
    "bytes": 9054,
    "sha256": "0c4d961d8b1de2941df102a4fe0cfb2094794058aa8654b220ddaf6554e43023",
    "sha1": "6be863e0438aaa802a2c0162578a381b7743b07f",
    "git_blob_sha": "8491e7a2f8810cd5a1c12bd5b1434e5e7c5115a3"
  },
  "LINK_SUCCESSOR.py": {
    "bytes": 11634,
    "sha256": "9be0e7898874b1dae3d6aaeb1d358585b7a28e8972efc929976abcb308652372",
    "sha1": "333d7328a77657ed455ad3db151c47721df3bdb2",
    "git_blob_sha": "e09c25116aed9541d0c82ab0f18073896f04b42f"
  },
  "CHECK_MACHINE.py": {
    "bytes": 9631,
    "sha256": "53b10e2fa6a84d037a612c510df1eba93fc960f16a102983f938761eb35f3a72",
    "sha1": "bbee7b7cd17123bc020ca4ca7b0e87b35a54ccf9",
    "git_blob_sha": "b8b2ef79b8b5d1b4cc6dd45e463f1091da57bc11"
  },
  "RUN_ONCE.py": {
    "bytes": 14727,
    "sha256": "246eedd858780ed12e011e5928c9a742204b20ba05c6b48e23ad07dbb1bf9496",
    "sha1": "fef4f372d3155b7bd9317b83c89b0c6bd9e1e215",
    "git_blob_sha": "e530b10ddda515179ac4790dd0d8c15ec5f08b26"
  },
  "CHECKOUT_INPUTS.json": {
    "bytes": 8038,
    "sha256": "5a35c718515d5ba633826c8f8b34030febcddb00f2628e4a3510e8e9f3df790b",
    "sha1": "0ed5a49c5b7b8fd57a23b3c116a707c1a9d7ed4a",
    "git_blob_sha": "948d8d5f18f8066caf5df8cf1e819efb5d9bfea6"
  },
  "heptatorch-owner-fusion-once-v1.yml": {
    "bytes": 3536,
    "sha256": "5ce73d18f8bc0445674e613d600a6da841939e6057ba6965e6f7533b0dc6d164",
    "sha1": "5927c6d50930dd0f305d345b330d86e217e5db61",
    "git_blob_sha": "d680f75a6cea4834c4dbbce1ba6a221051e7352d"
  },
  "CONTROLLER_DERIVATIONS.json": {
    "bytes": 25546,
    "sha256": "a9bfc0cdd69d1430cd8a08b7e08953eb738c2f890e0e812224926cfe6022d396",
    "sha1": "8f55340a15b9fa4aea4329a60ed3cea11db66e82",
    "git_blob_sha": "440ecdb71f9e7d9d2efae3d5f9da29c6c4604a25"
  },
  "CHECK_MODEL.original.py": {
    "bytes": 14390,
    "sha256": "5b9f9bbbafe3f258950da92d39432f72d73939ae08c99ca73874f6a96beb18ec",
    "sha1": "f129a33ece71b54082c6937e9aacc2a8633b0098",
    "git_blob_sha": "7c3d088877e20dc268c016d83e266d124059acb3"
  },
  "COMPILE_UNIT27.original.py": {
    "bytes": 9052,
    "sha256": "f6d3cc29613b826a4ede9d55cae00fec723e6853e6786a1ec3b8a8e6bd3d95be",
    "sha1": "2c27856a0a0cc7f73d3db22b82e3ca134cd9b478",
    "git_blob_sha": "b9882ac8eb7860ff40bb53b6b95df617512db0af"
  },
  "LINK_SUCCESSOR.original.py": {
    "bytes": 10944,
    "sha256": "2e666f36b846163d8c8a23f413ef1596f7c4ddd98396013fc14c16d127f29881",
    "sha1": "1ced184b4576cd8ca5da1cbd0699940060a6dbf6",
    "git_blob_sha": "057f44b6663192629dbfc5d20fa877e6b6b02ce0"
  },
  "TRIGGER.json": {
    "bytes": 672,
    "sha256": "271ca57b64f837f9b13ff5385f644cf040aa79c4bd6ed319923167d63f7ea554",
    "sha1": "e57b5eed4d996cb679fe6abf2881a3431aac745a",
    "git_blob_sha": "177ce82e7c9fd6c9a0205ab82fc40854ca3a7fb9"
  },
  "EXECUTION_PLAN.json": {
    "bytes": 15197,
    "sha256": "3beecda34088a6c5cca28822a3b6a90ed0cf6d540571766e4ee9705d879f4658",
    "sha1": "0af55f2f5553c57937e9a8442cce6129449815bd",
    "git_blob_sha": "65fa9be919259b0e76df14123a559a6b48b1fa0e"
  }
};

function reviewOwnerFusion(inputs, H) {
  function need(x,m){if(!x)throw Error(m);}
  function eqPin(b,p,m){const a=H(b);need(a.bytes===p.bytes&&a.sha256===p.sha256&&(!p.git_blob_sha||a.git_blob_sha===p.git_blob_sha),m);return a;}
  function short(p){return {bytes:p.bytes,sha256:p.sha256};}
  const names=Object.keys(REVIEWED).sort();
  need(Object.keys(inputs).sort().join("\n")===names.join("\n"),"exact complete reviewed source population");
  const checked=names.map(name=>({name,...eqPin(inputs[name],REVIEWED[name],"complete frozen source "+name)}));
  const trigger=JSON.parse(inputs["TRIGGER.json"]), index=JSON.parse(inputs["CHECKOUT_INPUTS.json"]);
  eqPin(inputs["CHECKOUT_INPUTS.json"],trigger.checkout_inputs,"entire trigger to index");
  need(index.files.length===33&&new Set(index.files.map(r=>r.name)).size===33,"all33 unique fixed input roles");
  const referenced=[];
  for(const row of index.files){
    const name=row.name.startsWith("inputs/")?row.name.slice(7):row.name;
    if(name in inputs){eqPin(inputs[name],row,"whole indexed reviewer input "+name);referenced.push(row.name);}
  }
  const derivations=JSON.parse(inputs["CONTROLLER_DERIVATIONS.json"]).controllers;
  need(derivations.length===3,"all three full controller relationships");
  const relations=[];
  for(const row of derivations){
    const source=inputs[row.original_file.replace(/^inputs\//,"")], target=inputs[row.candidate_file], d=row.derivation;
    need(typeof source==="string"&&typeof target==="string","both complete relation endpoints");
    need(/^[\x00-\x7f]*$/.test(source+target),"byte offsets equal ASCII string offsets");
    eqPin(source,d.original,"old controller identity");eqPin(target,d.candidate,"new controller identity");
    let v=source;const steps=[];
    for(const s of d.steps){
      eqPin(v,s.before,"complete intermediate before");
      need(Number.isSafeInteger(s.offset)&&s.offset>=0&&v.slice(s.offset,s.offset+s.before_utf8.length)===s.before_utf8,"precise source extent");
      v=v.slice(0,s.offset)+s.after_utf8+v.slice(s.offset+s.before_utf8.length);
      eqPin(v,s.after,"complete intermediate after");
      steps.push({label:s.label,offset:s.offset,before:short(s.before),after:short(s.after)});
    }
    need(v===target,"whole forward controller equal");
    for(const s of d.steps.slice().reverse()){
      need(v.slice(s.offset,s.offset+s.after_utf8.length)===s.after_utf8,"precise inverse extent");
      v=v.slice(0,s.offset)+s.before_utf8+v.slice(s.offset+s.after_utf8.length);
      eqPin(v,s.before,"whole inverse intermediate identity");
    }
    need(v===source,"whole inverse controller equal");
    relations.push({source:row.original_file,target:row.candidate_file,steps,forward_equal:true,inverse_equal:true});
  }
  const runner=inputs["RUN_ONCE.py"], workflow=inputs["heptatorch-owner-fusion-once-v1.yml"];
  const body=runner.slice(runner.indexOf("def execute("),runner.indexOf("def seal("));
  const phaseMatches=[...body.matchAll(/run\('([^']+)',[\s\S]*?\],(\d+)\)/g)].map(m=>({name:m[1],outer_timeout_seconds:Number(m[2])}));
  need(JSON.stringify(phaseMatches)===JSON.stringify([{name:"prepare",outer_timeout_seconds:100},{name:"original-owner-vm",outer_timeout_seconds:100},{name:"compile-unit27",outer_timeout_seconds:160},{name:"link-reuse63",outer_timeout_seconds:160},{name:"complete-machine-stack-startup",outer_timeout_seconds:160}]),"complete real phase order and current outer bounds");
  need(workflow.includes("github.run_attempt == 1")&&!/^\s*(schedule|workflow_dispatch):/m.test(workflow),"one push attempt and no schedule");
  need(workflow.includes("--property=MemoryMax=4294967296 --property=RuntimeMaxSec=600 --property=Nice=0"),"unchanged outer configured bounds");
  need(body.includes("all_original_resource_limits_retained=True")&&body.includes("after=cgroup();report="),"actual unqualified final resource boolean located");
  need(body.includes("stdout_EOF=True,stderr_EOF=True")&&body.includes("code=current.wait(timeout=timeout)")&&!body.includes("communicate("),"outer ordinary-file terminal markers located");
  const seal=runner.slice(runner.indexOf("def seal("),runner.indexOf("def main("));
  need(!seal.includes("'stdout.log'")&&!seal.includes("'stderr.log'")&&!seal.includes("'/payloads/'"),"exact limited critical log selection");
  return {
    schema:"heptatorch.owner-fusion.independent-source-review.v1",
    status:"PASS_EXACT_SOURCE_IDENTITIES_AND_30_EDIT_INVERSES_WITH_TWO_OPEN_OUTER_REPORT_FINDINGS",
    complete_source_files:checked,reviewed_index_roles:referenced,unread_index_bodies:index.files.filter(r=>!referenced.includes(r.name)).map(r=>r.name),
    complete_controller_relationships:relations,total_edits:relations.reduce((n,r)=>n+r.steps.length,0),
    phase_order:phaseMatches,original14_limits:index.original14_limits,
    observed_source_findings:[
      {id:"outer-ordinary-file-eof",file:"RUN_ONCE.py",function:"execute.run",classification:"evidence statement exceeds the implemented observation",fact:"The parent waits and reaps only its direct phase child, flushes ordinary log files, hashes them, and unconditionally records stdout_EOF/stderr_EOF=true. This is not a pipe EOF observation and does not prove descendant writers are gone.",scope:"The separate native compiler/linker communicate paths really collect their pipes; those paths are unchanged."},
      {id:"outer-final-resource-admission",file:"RUN_ONCE.py",function:"execute.finally",classification:"final resource admission is not enforced",fact:"Initial memory.max/cpu.max/nice are checked, but the final cgroup sample is only recorded before all_original_resource_limits_retained=True is emitted. Same cgroup identity, final limits, memory events delta and child cleanup have no rejection here.",scope:"The source still configures 4 GiB/600 s and child limits. This review does not assert a resource limit was actually exceeded."},
      {id:"log-capsule-scope",file:"RUN_ONCE.py",function:"seal",classification:"limited recovery scope",fact:"The bounded log capsule includes case rows and payload indexes but not payload body files or phase stdout/stderr. The always-uploaded artifact includes the complete tree.",scope:"Log transport alone must not be represented as a standalone complete semantic replay capsule."}
    ],
    Python_or_HIA_model_executed:false,native_tool_executed:false,new_CI_dispatched:false,actual_CI_outcome_observed:false,
    source_review_does_not_grant_runtime_or_fresh65_qualification:true,qualified:false
  };
}
