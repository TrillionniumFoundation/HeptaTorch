function generateWide3870ApplicationWorkflow(input,U){
 const id=typeof U==="function"?U:U.identity,need=(v,m)=>{if(!v)throw Error(m);};
 const app=input.application,contract=app.contract,native=JSON.parse(input.native_files["contract.json"]);
 need(contract.execution_enabled===false&&native.native_execution_enabled===false&&contract.native_producer.contract.sha256===id(input.native_files["contract.json"]).sha256,"both explicit inactive full contracts");
 need(contract.workflow_path===native.workflow_path&&contract.source.sha256===native.candidate.sha256,"same exact real native workflow/source");
 let current=input.parent_workflow;const original=current,edits=[];
 function edit(before,after,name,count=1){
  need(before!==after&&current.split(before).length-1===count,"exact edit "+name);
  const offsets=[];for(let p=current.indexOf(before);p>=0;p=current.indexOf(before,p+before.length))offsets.push(p);
  const next=current.split(before).join(after);
  edits.push({name,before,after,count,before_offsets:offsets,after_offsets:offsets.map((x,i)=>x+i*(after.length-before.length)),before_source:id(current),after_source:id(next)});current=next;
 }
 edit('name: "HIA main3870 wide Adam independent double-cold build (inactive draft)"','name: "HIA main3870 double-cold and original wide48-wide8 (inactive draft)"',"finite application title");
 edit('      - "tools/current_runtime/main3870_wide_adam_source_v1/**"\n','      - "tools/current_runtime/main3870_wide_adam_source_v1/**"\n      - "'+contract.namespace+'/**"\n',"own exact application trigger");
 const marker='          sparse-checkout: |\n',at=current.indexOf(marker),end=current.indexOf("      -\n",at);
 need(at>=0&&end>at,"original current checkout boundary");
 edit(current.slice(at,end),current.slice(at,end)+'            '+contract.namespace+'\n',"append new application source root only");
 const split=current.split("      -\n");need(split.length===16,"complete original fifteen steps");
 const historical='      -\n        name: "Check out exact historical wide48 and wide8 archive bytes"\n        uses: "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"\n        with:\n          ref: "'+contract.historical_reference.commit+'"\n          path: ".toolchain/wide3870-historical-reference"\n          persist-credentials: false\n          fetch-depth: 1\n          filter: "blob:none"\n          sparse-checkout: |\n            '+contract.historical_reference.consumer_path+'\n';
 const sourceStep="      -\n"+split[4];edit(sourceStep,historical+sourceStep,"insert fixed historical checkout before source admission");
 const pins={...input.parent_pins};
 for(const [name,raw]of Object.entries(app.files)){const path=contract.namespace+"/"+name;need(!(path in pins),"new independent application path");pins[path]=id(raw);}
 const ordered=Object.fromEntries(Object.keys(pins).sort().map(x=>[x,pins[x]]));
 const ps=current.indexOf("          pins = "),pe=current.indexOf("\n          for name, pin in pins.items():",ps);
 need(ps>=0&&pe>ps,"complete original source pin dictionary");
 const encoded=JSON.stringify(ordered,null,2).split("\n").map((s,i)=>(i===0?"          pins = ":"          ")+s).join("\n");
 edit(current.slice(ps,pe),encoded,"whole native-and-application exact pin dictionary");
 const historyProgram=[
 "import hashlib, json, os, stat",
 "from pathlib import Path",
 "root = Path(os.environ['GITHUB_WORKSPACE']).resolve(strict=True)",
 "source = root / "+JSON.stringify(contract.namespace),
 "raw = (source / 'contract.json').read_bytes()",
 "assert hashlib.sha256(raw).hexdigest() == "+JSON.stringify(id(app.files["contract.json"]).sha256),
 "contract = json.loads(raw)",
 "assert contract['source'] == "+JSON.stringify(contract.source),
 "fixed = contract['historical_reference']",
 "historical = root / '.toolchain/wide3870-historical-reference' / fixed['consumer_path']",
 "assert historical.resolve(strict=True) == historical",
 "fields = ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')",
 "records = {}",
 "for name, pin in fixed['complete_fixed_files'].items():",
 "    path = historical / name",
 "    before = path.lstat()",
 "    assert path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode) and before.st_nlink == 1",
 "    body = path.read_bytes(); after = path.lstat()",
 "    assert all(getattr(before, k) == getattr(after, k) for k in fields)",
 "    assert dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest()) == pin",
 "    records[name] = dict(identity=pin, physical={k:str(getattr(before,k)) for k in fields})",
 "assert len(records) == 82",
 "report = dict(schema='heptatorch.wide3870.historical-reference-complete-input-custody.v1',",
 "    status='PASS_COMPLETE_FIXED_HISTORICAL_REFERENCE_INPUTS_ONLY', complete_inputs=records,",
 "    fixed_commit=fixed['commit'], archive=fixed['archive'], index=fixed['index'],",
 "    archive_members_restored=False, native_executed=False, Torch_executed=False)",
 "target = Path(os.environ['RUNNER_TEMP']) / 'hia-main3870-wide-adam/historical-reference-inputs.json'",
 "with target.open('xb') as stream:",
 "    stream.write((json.dumps(report, sort_keys=True, indent=2)+'\\n').encode())",
 "assert json.loads(target.read_bytes()) == report",
 "print(json.dumps({k:report[k] for k in ('schema','status','fixed_commit','archive','index','archive_members_restored','native_executed','Torch_executed')},sort_keys=True))"
 ].join("\n");
 const historyStep='      -\n        name: "Verify all82 complete immutable historical reference transport files"\n        id: "wide_reference_inputs"\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B - <<\'PY\'\n'+historyProgram.split("\n").map(s=>"          "+s).join("\n")+"\n          PY\n";
 const linkerStart='      -\n        name: "Bind complete actual historical linker evidence and admit current streamed source"\n';
 edit(linkerStart,historyStep+linkerStart,"complete historical input admission before any new native tools");
 const appStep='      -\n        name: "Execute every original wide48 and wide8 case on both current3870 images"\n        id: "wide48_wide8"\n        if: "always() && steps.cold.outcome == \'success\' && steps.wide_reference_inputs.outcome == \'success\'"\n        run: |\n          set -euo pipefail\n          python3.12 -I -S -B '+contract.namespace+'/controller.py --producer-root "$GITHUB_WORKSPACE" --gate-root "$RUNNER_TEMP/hia-main3870-wide-adam" --base "$GITHUB_WORKSPACE/.toolchain/object-stream-baseline" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --historical-root "$GITHUB_WORKSPACE/.toolchain/wide3870-historical-reference" --output "$RUNNER_TEMP/hia-main3870-wide-adam/applications/wide48-8" --contract-sha256 '+id(app.files["contract.json"]).sha256+'\n';
 const custody='      -\n        name: "Preserve every original attempted tool input without changing failures"\n';
 edit(custody,appStep+custody,"all independent applications before original always custody and complete archive");
 need((current.match(/^      -$/gm)||[]).length===18&&current.includes("    if: false\n"),"complete inactive18-step workflow");
 need(!/^    env:\r?$/m.test(current),"no job-level dynamic environment");
 need((current.match(/--phase /g)||[]).length===8,"all seven native stages and final custody retained");
 let inverse=current;
 for(const e of [...edits].reverse()){
  for(const p of [...e.after_offsets].reverse()){need(inverse.slice(p,p+e.after.length)===e.after,"inverse coordinate "+e.name);inverse=inverse.slice(0,p)+e.before+inverse.slice(p+e.after.length);}
 }
 need(inverse===original,"entire original fifteen-step workflow inverse");
 const oldSteps=original.split("      -\n").slice(1),newSteps=current.split("      -\n").slice(1);
 const oldToNew=[0,1,2,4,6,7,8,9,10,11,13,14,15,16,17];
 for(let i=1;i<15;i++)if(i!==3)need(oldSteps[i]===newSteps[oldToNew[i]],"entire original unchanged step "+i);
 return{schema:"heptatorch.wide3870.inactive-wide48-wide8-workflow-derivation.v1",workflow_path:contract.workflow_path,workflow:current,workflow_identity:id(current),
 complete_original:original,complete_edits:edits,whole_original_inverse:true,unchanged_original_steps:13,
 native_controller_sources_modified:false,complete_pins:ordered,current_pins:Object.keys(ordered).length,
 historical_complete_files:contract.historical_reference.complete_fixed_files,historical_pins:82,step_count:18,
 old_to_new_steps:oldToNew,complete_historical_input_program:historyProgram,complete_application_step:appStep,
 source_preflight_actual_receipt:null,actual_runtime_image:null,execution_enabled:false,workflow_dispatched:false};
}