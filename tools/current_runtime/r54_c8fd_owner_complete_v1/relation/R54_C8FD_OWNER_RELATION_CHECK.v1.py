"""Read the complete two Owner observations and verify the exact current-to-prior
source/call/step relation. Model populations are not executed by this controller.
"""
import copy,hashlib,json,os,resource,signal,sys,time,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=path;exec(compile(b,path,"exec"),m.__dict__);return m
def bounded(raw,p):
 z=zlib.decompressobj();b=z.decompress(raw,p["bytes"]+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(b)==p,"full bounded exact zlib");return b
def put(path,b):
 with Path(path).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(Path(path).read_bytes()==b,"whole create-only readback");return dict(path=str(path),**pin(b))
def packed(path,v):
 raw=enc(v);b=zlib.compress(raw,9);need(zlib.decompress(b)==raw,"whole compression inverse");return dict(compressed=put(path,b),decoded=pin(raw))
def main(q):
 resource.setrlimit(resource.RLIMIT_CPU,(115,115));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120)
 start=time.monotonic();cpu=time.process_time();out=Path(q["output"]);need(not out.exists(),"fresh controlled output");out.mkdir()
 need(q["resource"]==dict(cpu_seconds=115,alarm_seconds=120,outer_seconds=125,memory_bytes=2147483648),"original Owner diagnostic resource retained")
 raw=Path(q["factory"]["path"]).read_bytes();need(pin(raw)==ident(q["factory"]),"full current factory")
 F=module("_owner_relation_factory",raw,q["factory"]["path"]);read=F.Reader();need(read(q["factory"])==raw,"complete stable factory read")
 read(q["controller"]);RR=read(q["relation"]);R=module("_current130_owner_relation",RR,q["relation"]["path"])
 builder=read(q["builder"]);need(pin(builder)==dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),"complete original parser")
 M=module("_owner_relation_original_parser",builder,q["builder"]["path"])
 before=read(q["prior_semantic"]);after=read(q["current_semantic"]);bp=M.parse_source(before);ap=M.parse_source(after)
 olddefs=bp["definitions"];newdefs=ap["definitions"];need(len(olddefs)==4461 and len(newdefs)==4470,"whole old/current semantic definitions")
 oldraw=bounded(read(q["prior_owner"]["compressed"]),q["prior_owner"]["decoded"]);newraw=bounded(read(q["current_owner"]["compressed"]),q["current_owner"]["decoded"]);diffraw=bounded(read(q["difference"]["compressed"]),q["difference"]["decoded"])
 unionraw=read(q["union"]);oldspecraw=read(q["prior_union"]);current=json.loads(newraw);prior=json.loads(oldraw);difference=json.loads(diffraw);union=json.loads(unionraw)
 normalized,proof=R.verify(current,newraw,oldraw,diffraw,unionraw,oldspecraw,olddefs,newdefs)
 need(enc(normalized)==oldraw and proof["counts"]==dict(source=134,calls=474,steps=25),"entire positive result and all633 fields")
 outputs={"complete_relation":packed(out/"COMPLETE_CURRENT130_TO_PRIOR70_RELATION.json.zlib",proof)}
 negative=[]
 def check(label,change):
  state=dict(current=copy.deepcopy(current),expected_raw=newraw,prior_raw=oldraw,difference_raw=diffraw,union_raw=unionraw,prior_spec_raw=oldspecraw,olddefs=olddefs,newdefs=newdefs)
  mutation=change(state);rejected=False;error=None
  try:R.verify(state["current"],state["expected_raw"],state["prior_raw"],state["difference_raw"],state["union_raw"],state["prior_spec_raw"],state["olddefs"],state["newdefs"])
  except Exception as e:rejected=True;error=dict(type=type(e).__name__,text=str(e))
  need(rejected,"complete controlled input must reject: "+label)
  negative.append(dict(label=label,rejected=True,error=error,complete_mutation=mutation,full_argument_pins={k:pin(v)for k,v in state.items()if isinstance(v,bytes)},no_model_execution=True))
 def repin(s):
  s["expected_raw"]=enc(s["current"]);d=copy.deepcopy(difference);d["differences"]=R.differences(prior,s["current"]);d["new"]["decoded"]=pin(s["expected_raw"]);s["difference_raw"]=enc(d)
 def stale_fresh(s):
  old=s["current"]["constructor"]["answer"];s["current"]["constructor"]["answer"]=old+1
  return dict(path="/constructor/answer",before=old,after=old+1)
 def functional(s):
  before=copy.deepcopy(s["current"]["constructor"]);s["current"]["constructor"]["error"]=1
  s["current"]["constructor"]["calls"]["dptr"]=prior["constructor"]["calls"]["dptr"];repin(s)
  return dict(path="/constructor",before=before,after=s["current"]["constructor"],complete_recomputed_difference=json.loads(s["difference_raw"]))
 def missing_difference(s):
  d=copy.deepcopy(difference);removed=d["differences"].pop();s["difference_raw"]=enc(d)
  return dict(removed_complete_row=removed,complete_mutated_difference=d)
 def changed_difference(s):
  d=copy.deepcopy(difference);r=next(x for x in d["differences"]if x["path"]=="/constructor/calls/dptr");before=copy.deepcopy(r);r["before"]+=1;s["difference_raw"]=enc(d)
  return dict(before=before,after=r)
 def noncanonical(s):
  s["prior_raw"]=oldraw+b" ";return dict(original=pin(oldraw),mutant=pin(s["prior_raw"]),appended_utf8=" ")
 def prefix(s):
  u=copy.deepcopy(union);o=json.loads(oldspecraw);name=sorted(o["functions"])[0];before=copy.deepcopy(u["functions"][name]);u["functions"][name]["exact_edits"][0]["before"]+="\n"
  s["union_raw"]=enc(u);s["current"]["spec"]=pin(s["union_raw"]);repin(s)
  return dict(function=name,before=before,after=u["functions"][name])
 def current_body(s):
  name="gradient_leaf_state_r53_v1";before=newdefs[name];mutated=before+b"\n";s["newdefs"]=dict(newdefs);s["newdefs"][name]=mutated
  return dict(function=name,before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(mutated),whole_utf8=mutated.decode()))
 def prior_body(s):
  name=sorted(json.loads(oldspecraw)["functions"])[0];before=olddefs[name];mutated=before+b"\n";s["olddefs"]=dict(olddefs);s["olddefs"][name]=mutated
  return dict(function=name,before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(mutated),whole_utf8=mutated.decode()))
 def zero_counter(s):
  before=s["current"]["constructor"]["calls"]["dptr"];s["current"]["constructor"]["calls"]["dptr"]=0;repin(s)
  return dict(path="/constructor/calls/dptr",before=before,after=0)
 def unreachable(s):
  before=copy.deepcopy(s["current"]["constructor"]["calls"]);s["current"]["constructor"]["calls"]["dptr"]=prior["constructor"]["calls"]["dptr"]
  s["current"]["constructor"]["calls"]["source_unreachable_test_sentinel"]=1;repin(s)
  return dict(path="/constructor/calls",before=before,after=s["current"]["constructor"]["calls"])
 def unexplained_steps(s):
  before=copy.deepcopy(s["current"]["readonly_controls"][0]);s["current"]["readonly_controls"][0]["steps"]+=1
  original_constructor=s["current"]["constructor"]["steps"];s["current"]["constructor"]["steps"]=prior["constructor"]["steps"];repin(s)
  return dict(first_record_before=before,first_record_after=s["current"]["readonly_controls"][0],constructor_steps_before=original_constructor,constructor_steps_after=prior["constructor"]["steps"])
 for label,fn in(("fresh-model-field-not-observed",stale_fresh),("repinned-functional-state-change",functional),("missing-recorded-difference",missing_difference),("changed-difference-preimage",changed_difference),("noncanonical-prior-complete-result",noncanonical),("repinned-original70-edit-prefix",prefix),("wrong-current-whole-helper-body",current_body),("wrong-prior-whole-function-body",prior_body),("repinned-zero-VM-call-counter",zero_counter),("repinned-call-with-no-source-path",unreachable),("repinned-steps-with-no-changed-source",unexplained_steps)):check(label,fn)
 need(len(negative)==11 and all(r["rejected"]for r in negative),"all eleven complete relation rejection controls")
 outputs["complete_negatives"]=packed(out/"COMPLETE_RELATION_NEGATIVE_CONTROLS.json.zlib",dict(schema="r54.c8fd.complete-original-owner-relation-controls.v1",controls=negative,count=11))
 outputs["normalized_prior"]=packed(out/"NORMALIZED_PRIOR70_OWNER.json.zlib",normalized)
 outputs["complete_input_readback"]=put(out/"COMPLETE_INPUT_READBACK.json",enc(read.finish()))
 report=dict(schema="r54.c8fd.current130-to-prior70-owner-relation-report.v1",status="PASS_COMPLETE_OWNER_RELATION_AND11_REJECTIONS_ONLY",relation=q["relation"],source_inputs={k:q[k]for k in("current_semantic","prior_semantic","union","prior_union","prior_owner","current_owner","difference")},counts=proof["counts"],all633_full_forward_inverse=True,all_other_functional_error_memory_lifetime_fields_identical=True,complete_call_and_step_source_paths_recomputed=True,all_counter_fields_preserved=True,negative_controls=11,outputs=outputs,resource=q["resource"],elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 row=put(out/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=row,counts=report["counts"],negative_controls=11),sort_keys=True),flush=True)
if __name__=="__main__":main(json.loads(sys.stdin.buffer.read()))
