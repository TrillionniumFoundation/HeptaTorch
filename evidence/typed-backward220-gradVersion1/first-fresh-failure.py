from pathlib import Path
import sys,json,hashlib,traceback
root=Path("/home/qian-qi/heptatorch-1b03-backward220-src")
package=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/tests/typed_view_vjp_common_v1")
sys.path.insert(0,str(package));import support
f=support.framework()
original=json.loads((root/"typed-backward136-reference-a/reference/observations.jsonl").read_bytes().splitlines()[0])
assert original["spec"]["index"]==0
run=f.native.CapturedRun(f.wire,f.observe,root/"common2012-final-a/native/heptatorch",root/"first-fresh136-version-check")
run.view_counts={};run.vjp_counts={}
try:
 handles,state=f.gate.begin_case(run,dict(spec=original["spec"],original=dict(spec=original["spec"],before=original["stages"][0]["images"])))
 run.call(((220,1,1,handles["input"],handles["seed"],1,0,0),),label="fresh-first-backward")
 grad=run.call(((220,1,2,state["base"],0,0,0,0),),label="fresh-real-leaf-grad")[0]["value"]
 owner=run.owner("fresh-grad-complete-owner",True)
 memory=f.observe.Memory(owner["bytes"])
 snapshot,physical=f.gate.capture(memory,grad,"export_grad",state)
 expected=original["stages"][1]["images"]["grad0"]
 run.structural.append(dict(label="actual-first-grad-vs-complete-fresh-reference",actual=snapshot,expected=expected,physical=physical,original_row_sha256=hashlib.sha256((root/"typed-backward136-reference-a/reference/observations.jsonl").read_bytes().splitlines(keepends=True)[0]).hexdigest()))
 f.gate.retained.compare_capture(snapshot,expected,"complete-fresh-grad17")
 run.finish()
 print(json.dumps(dict(status="PASS_FIRST_FRESH_GRAD17")))
except BaseException as error:
 run.failure()
 report=dict(status="FAIL_FIRST_FRESH_GRAD17",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
 support.dump(root/"first-fresh136-version-check/failure.json",report)
 print(json.dumps(report),flush=True)
 raise
