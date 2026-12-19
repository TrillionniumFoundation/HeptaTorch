function buildOriginal94Workflow(originalRaw,application,reference,identity){
 const clone=x=>JSON.parse(JSON.stringify(x)),need=(x,m)=>{if(!x)throw Error(m)};
 const old=JSON.parse(originalRaw),wf=clone(old),ns=application.namespace,c=application.contract;
 const path=c.workflow_path,steps=clone(old.jobs.native.steps),checkout=steps[0].uses;
 const expected=Object.fromEntries(Object.entries(application.files).map(([name,raw])=>[ns+"/"+name,identity(raw)]));
 Object.assign(expected,c.original_stage_inputs);
 const newCheckout=clone(steps[0]);newCheckout.name="Checkout exact current3439 native inputs and original94 application";
 const sparse=new Set(newCheckout.with["sparse-checkout"].trim().split("\n"));
 sparse.add("/"+ns+"/");sparse.add("/"+path);
 for(const name of Object.keys(c.original_stage_inputs))sparse.add("/"+name);
 newCheckout.with["sparse-checkout"]=[...sparse].sort().join("\n")+"\n";
 const orig="tests/int64_matmul3033_v1";
 const oldCheckout={name:"Checkout complete immutable original94 suite and all41 original files",uses:checkout,with:{
  ref:c.baseline_commit,path:".toolchain/int64-original94-base","persist-credentials":false,"fetch-depth":1,
  "sparse-checkout-cone-mode":false,"sparse-checkout":Object.keys(c.original_suite_inputs).sort().map(x=>"/"+orig+"/"+x).join("\n")+"\n"}};
 const refNames=[reference.mapping.path,reference.custody_manifest.path,
 ...Object.keys(reference.files).map(x=>reference.input_prefix+"/"+x),
 ...reference.custody_parts.map(x=>reference.custody_prefix+"/"+x.path)];
 need(new Set(refNames).size===71,"all26 reference sources,43 custody parts,mapping andmanifest");
 const refCheckout={name:"Checkout complete historical92 reports, fixed sources and all43 custody parts",uses:checkout,with:{
  ref:c.fixed_reference.publication,path:".toolchain/int64-fixed92-reference","persist-credentials":false,"fetch-depth":1,
  "sparse-checkout-cone-mode":false,"sparse-checkout":refNames.sort().map(x=>"/"+x).join("\n")+"\n"}};
 const preflight={name:"Verify all current original94 source pins and compile every complete Python module",run:
  "set -euo pipefail\nulimit -s 8192\npython3.12 -I -S -B - <<'PY'\nimport ast,hashlib,stat,sys,textwrap\nfrom pathlib import Path\nassert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode\nexpected="+JSON.stringify(expected)+"\nfor name,wanted in expected.items():\n    p=Path(name);before=p.lstat();assert p.resolve(strict=True).is_file() and not p.is_symlink() and stat.S_ISREG(before.st_mode) and before.st_nlink==1\n    raw=p.read_bytes();after=p.lstat();assert len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns'))\n    assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==wanted,name\n    if name.endswith('.py'):\n        text=raw.decode('utf-8');text=textwrap.dedent(text) if name.endswith('/historical-reference-block.py') else text\n        compile(ast.parse(text),name,'exec',dont_inherit=True,optimize=0)\nprint('PASS_COMPLETE_ORIGINAL94_APPLICATION_RECEIVING_SOURCE',len(expected),flush=True)\nPY\n"};
 const env={
  RETAINED_INT643439_AFFINITY_ROOT:"${{ runner.temp }}/hia-retained-int643439-affinity-native",
  INT64_ORIGINAL94_ROOT:"${{ runner.temp }}/hia-retained-int643439-affinity-native/original94",
  INT64_ORIGINAL94_ARTIFACT:"${{ runner.temp }}/hia-int64-original94-combined3439-artifact"};
 const cmd=x=>"set -euo pipefail\nulimit -s 8192\n"+x+"\n";
 const source={name:"Execute complete original94 Python source and derivation gates",id:"original94_source",env:clone(env),run:cmd(
  'python3.12 -I -S -B '+ns+'/check.py --original-root "$GITHUB_WORKSPACE/.toolchain/int64-original94-base/tests/int64_matmul3033_v1" --reference-source "$GITHUB_WORKSPACE/.toolchain/int64-fixed92-reference" --output "$INT64_ORIGINAL94_ROOT/source-check"')};
 const prepare={name:"Bind both same-workspace cold images and receive the complete historical92 reference",id:"original94_prepare",env:clone(env),run:cmd(
  'python3.12 -I -S -B '+ns+'/stage.py --producer-root "$GITHUB_WORKSPACE" --native-baseline "$GITHUB_WORKSPACE/.toolchain/public32-fixed-base" --upstream "$GITHUB_WORKSPACE/.toolchain/hepta" --source "$RETAINED_INT643439_AFFINITY_ROOT/admission" --cold "$RETAINED_INT643439_AFFINITY_ROOT/cold" --original-root "$GITHUB_WORKSPACE/.toolchain/int64-original94-base/tests/int64_matmul3033_v1" --reference-source "$GITHUB_WORKSPACE/.toolchain/int64-fixed92-reference" --output "$INT64_ORIGINAL94_ROOT/admission"')};
 const side=(side)=>({name:"Execute original94 native/pure/fixed92 on cold image "+side,id:"original94_"+side,
  if:"always() && !cancelled() && steps.original94_prepare.outcome == 'success'",env:clone(env),run:cmd(
  "python3.12 -I -S -B - <<'PY'\nimport hashlib,json,os,sys\nfrom pathlib import Path\nroot=Path(os.environ['INT64_ORIGINAL94_ROOT']);stage=json.loads((root/'admission/result.json').read_bytes())\nassert stage['status']=='PASS_COMBINED3439_ORIGINAL94_REFERENCE_AND_COLD_PREPARATION'\nside="+JSON.stringify(side)+"\nrow=stage['images'][side];cfg=Path(row['path']);raw=cfg.read_bytes()\nassert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==row['identity']\nargv=[sys.executable,'-I','-S','-B',"+JSON.stringify(ns+"/run.py")+",'--original-root',str(Path(os.environ['GITHUB_WORKSPACE'])/'.toolchain/int64-original94-base/tests/int64_matmul3033_v1'),'--config',str(cfg),'--config-sha256',row['identity']['sha256'],'--output',str(root/side)]\nos.execv(sys.executable,argv)\nPY")});
 const join={name:"Join both whole original94 native/Owner replays and unchanged14field reference comparisons",id:"original94_qualify",
  if:"always() && !cancelled() && steps.original94_prepare.outcome == 'success'",env:clone(env),run:cmd(
  'python3.12 -I -S -B '+ns+'/qualify.py --preparation "$INT64_ORIGINAL94_ROOT/admission" --native-a "$INT64_ORIGINAL94_ROOT/a" --native-b "$INT64_ORIGINAL94_ROOT/b" --output "$INT64_ORIGINAL94_ROOT/qualification"')};
 const archive={name:"Archive every original94 attempted byte and independently read all members back",if:"always()",env:clone(env),run:cmd(
  'python3.12 -I -S -B '+ns+'/archive.py --base "$GITHUB_WORKSPACE/.toolchain/public32-fixed-base" --root "$RETAINED_INT643439_AFFINITY_ROOT" --output "$INT64_ORIGINAL94_ARTIFACT" --contract-sha256 '+identity(application.files["contract.json"]).sha256)};
 const upload={name:"Upload all attempted native and original94 evidence",id:"original94_evidence",if:"always()",uses:steps[11].uses,
  with:{name:"hia-int64-original94-combined3439-${{ github.run_id }}-${{ github.run_attempt }}",
   path:"${{ runner.temp }}/hia-int64-original94-combined3439-artifact/","if-no-files-found":"error",
   "include-hidden-files":true,"retention-days":30,"compression-level":6}};
 const official=clone(steps[12]);official.name="Record official full original94 application artifact identity";
 official.env={NATIVE_ARTIFACT_ID:"${{ steps.original94_evidence.outputs.artifact-id }}",
  NATIVE_ARTIFACT_DIGEST:"${{ steps.original94_evidence.outputs.artifact-digest }}",
  NATIVE_ARTIFACT_URL:"${{ steps.original94_evidence.outputs.artifact-url }}"};
 official.run=official.run.replace("CURRENT3439_RETAINED_INT64_AFFINITY_NATIVE_ARTIFACT_IDENTITY","ORIGINAL94_COMBINED3439_COMPLETE_APPLICATION_ARTIFACT_IDENTITY");
 wf.name="Run unchanged original94 on two fresh combined3439 Int64 images";
 wf.on.push.paths=[ns+"/**",path];wf.concurrency.group="hia-int64-original94-combined3439-${{ github.ref }}";
 wf.jobs.native.steps=[newCheckout,oldCheckout,refCheckout,preflight,...steps.slice(1),
   source,prepare,side("a"),side("b"),join,archive,upload,official];
 need(wf.jobs.native["timeout-minutes"]===360&&!wf.jobs.native.env,"original job budget and runner context at step only");
 const originalStepIndices=[0,...Array.from({length:12},(_,i)=>i+4)];
 for(let i=1;i<steps.length;i++)need(JSON.stringify(wf.jobs.native.steps[originalStepIndices[i]])===JSON.stringify(steps[i]),"entire original native step preserved "+i);
 return{path,source:JSON.stringify(wf,null,2)+"\n",original:identity(originalRaw),identity:identity(JSON.stringify(wf,null,2)+"\n"),
  original_native_steps:13,whole_original_native_steps_preserved:12,extended_checkout_only:true,
  original_step_indices:originalStepIndices,steps:wf.jobs.native.steps.length,
  complete_preflight_pins:expected,reference_input_paths:refNames,
  fresh_native_compiler_linker_children:126,native_recipe_processes:188,prerequisite_native_processes:2,Torch_executed_this_run:false};
}