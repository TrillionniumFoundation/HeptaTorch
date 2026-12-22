function deriveDepth3GatePrefixFix(I,B,H) {
  const checks=[];
  function need(v,label){if(!v)throw new Error(label);checks.push(label);}
  function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
  function read(pin){const raw=B[pin.blob_sha];need(typeof raw==="string","complete before body "+pin.path);const id=H.identity(raw);need(id.blob_sha===pin.blob_sha&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"whole before identity "+pin.path);return raw;}
  function one(raw,before,after,label){const p=raw.indexOf(before);need(p>=0&&raw.indexOf(before,p+before.length)<0,"unique "+label);return{offset:p,before,after};}
  function apply(raw,edits){let out=raw;let end=-1;for(const e of edits){need(e.offset>=end&&raw.slice(e.offset,e.offset+e.before.length)===e.before,"ordered exact forward span");end=e.offset+e.before.length;}for(const e of [...edits].reverse())out=out.slice(0,e.offset)+e.after+out.slice(e.offset+e.before.length);return out;}
  function record(role,pin,before,after,edits){const actual=apply(before,edits);need(actual===after,"complete forward "+role);let inv=after,delta=0;const inverse=[];for(const e of edits){inverse.push({offset:e.offset+delta,before:e.after,after:e.before});delta+=e.after.length-e.before.length;}for(const e of [...inverse].reverse()){need(inv.slice(e.offset,e.offset+e.before.length)===e.before,"exact inverse span "+role);inv=inv.slice(0,e.offset)+e.after+inv.slice(e.offset+e.before.length);}need(inv===before,"complete inverse "+role);return{role,path:pin.path,before:{...pin},after:{path:pin.path,...H.identity(after)},before_text:before,after_text:after,forward_edits:edits,inverse_edits:inverse};}
  need(I.schema==="heptatorch.depth3.gate-prefix-fixed-input.v1","fixed input schema");
  need(I.original_run_id===51089711433&&I.original_job_id===157756260482&&I.original_head==="c4e96f8d22cc426bc1f7936309caedce08328a35","actual failed execution identity");
  const gate=read(I.before.gate),fixture=read(I.before.fixture),workflow=read(I.before.workflow);
  const oldLine='PREFIX="continuation/f64_nested_binary_v1/native-qualification-v1/"';
  const newLine='PREFIX="continuation/f64_nested_binary_depth3_v1/native-qualification-v1/"';
  const gateEdit=one(gate,oldLine,newLine,"sole wrong live PREFIX");
  const gateAfter=gate.slice(0,gateEdit.offset)+newLine+gate.slice(gateEdit.offset+oldLine.length);
  const gateRecord=record("gate",I.before.gate,gate,gateAfter,[gateEdit]);
  const F=JSON.parse(fixture);
  need(JSON.stringify(F,null,2)+"\n"===fixture,"saved original fixture serialization");
  need(same(F.programs.gate,I.before.gate),"original fixture whole gate pin");
  const original=JSON.parse(fixture);
  F.programs.gate=gateRecord.after;
  const fixtureAfter=JSON.stringify(F,null,2)+"\n";
  const fixtureEdits=[];
  for(const k of ["blob_sha","bytes","sha256"]){
    const old=JSON.stringify(I.before.gate[k]),updated=JSON.stringify(gateRecord.after[k]);
    if(old!==updated)fixtureEdits.push(one(fixture,old,updated,"fixture gate "+k));
  }
  fixtureEdits.sort((a,b)=>a.offset-b.offset);
  const fixtureRecord=record("fixture",I.before.fixture,fixture,fixtureAfter,fixtureEdits);
  const restored=JSON.parse(fixtureAfter);restored.programs.gate=original.programs.gate;
  need(JSON.stringify(restored,null,2)+"\n"===fixture,"only programs.gate changed; full scopes and HIA inputs retained");
  const beforeTuple="FIXTURE="+JSON.stringify(I.before.fixture);
  const afterTuple="FIXTURE="+JSON.stringify(fixtureRecord.after);
  const tupleEdit=one(workflow,beforeTuple,afterTuple,"whole workflow FIXTURE tuple");
  const workflowEdits=[tupleEdit];
  let pos=0,count=0;while((pos=workflow.indexOf(I.before.fixture.sha256,pos))>=0){if(pos<tupleEdit.offset||pos>=tupleEdit.offset+tupleEdit.before.length){workflowEdits.push({offset:pos,before:I.before.fixture.sha256,after:fixtureRecord.after.sha256});count++;}pos+=I.before.fixture.sha256.length;}
  need(count===5,"five remaining original fixture digest arguments and report assertion");
  workflowEdits.sort((a,b)=>a.offset-b.offset);
  const workflowAfter=apply(workflow,workflowEdits);
  const workflowRecord=record("workflow",I.before.workflow,workflow,workflowAfter,workflowEdits);
  need(!workflowAfter.includes(I.before.fixture.sha256)&&!workflowAfter.includes(I.before.fixture.blob_sha),"no stale live fixture identity in workflow");
  const newPrefix="continuation/f64_nested_binary_depth3_v1/native-qualification-v1/";
  need(I.before.fixture.path===newPrefix+"fixture-input.json","correct strict fixture path");
  for(const role of ["gate","build","run"])need(F.programs[role].path===newPrefix+role+".py","correct strict "+role+" phase path");
  need(gateAfter.includes('and fixture_path==root/PREFIX/"fixture-input.json"')&&gateAfter.includes('own_pin["path"]==PREFIX+"gate.py"')&&gateAfter.includes('child_pin["path"]==PREFIX+args.phase+".py"'),"all three original strict path predicates preserved");
  need((workflow.match(/^\s+- name:/gm)||[]).length===(workflowAfter.match(/^\s+- name:/gm)||[]).length,"all workflow step names and count unchanged by identity edits");
  return{schema:"heptatorch.depth3.gate-prefix-complete-forward-inverse.v1",status:"SOURCE_ONLY_MINIMAL_PATH_FIX",input:I,checks,check_count:checks.length,outputs:[gateRecord,fixtureRecord,workflowRecord],actual_CPython:false,actual_candidate_compiler:false,actual_native:false,actual_Torch:false,full_PyTorch_qualification:false,root_cause:"Published depth3 gate retained the binary_v1 PREFIX. The original exact fixture path predicate rejected before the candidate build child was started.",scope:"One PREFIX literal plus exact gate-to-fixture-to-workflow identity propagation. No HIA, source predicates, process predicates, numerical cases, budgets, or failure behavior changed."};
}
