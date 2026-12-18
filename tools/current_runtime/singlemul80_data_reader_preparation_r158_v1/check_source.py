"""Source-only whole inverse and AST check; never imports the data readers."""
import argparse,ast,hashlib,json,os
from pathlib import Path
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def definitions(tree):
 return {x.name:ast.dump(x,include_attributes=False) for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
def calls(tree):
 return [x for x in ast.walk(tree) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=="need"]
def main():
 p=argparse.ArgumentParser();p.add_argument("--config",type=Path,required=True);p.add_argument("--sha256",required=True);a=p.parse_args()
 raw=a.config.read_bytes();need(hashlib.sha256(raw).hexdigest()==a.sha256,"whole frozen config")
 c=json.loads(raw);root=Path(c["root"]);out=Path(c["output"])
 need(not out.exists(),"fresh source-only output");out.mkdir(parents=True,mode=0o700)
 before={}
 def read(name):
  b=(root/name).read_bytes();need(pin(b)==c["inputs"][name],"complete source input: "+name);before[name]=b;return b
 try:
  ledger=json.loads(read("whole-reader-inverse.json"));cases=json.loads(read("cases.json"))
  outer=json.loads(read("actual-outer.json"));archive=json.loads(read("actual-archive-report.json"))
  need(ledger["status"]=="SOURCE_PREPARATION_ONLY_NOT_BOUND_OR_EXECUTED","explicit unfinished reader scope")
  need(ledger["source_sha256"]==outer["source"]["sha256"]==archive["source"]["sha256"],"actual same source")
  need(ledger["native_sha256"]==outer["native"]["sha256"]==archive["native"]["sha256"],"actual same native")
  counts=dict(cases=len(cases),events=sum(len(x["actions"]) for x in cases),
   backwards=sum(sum(y.startswith("backward") for y in x["actions"]) for x in cases),
   errors=sum(x["error_events"] for x in cases),
   mutations=sum(sum(y.startswith("mutate_") for y in x["actions"]) for x in cases),
   releases=sum(sum(y.startswith("release_") for y in x["actions"]) for x in cases))
  need(counts==dict(cases=80,events=240,backwards=204,errors=16,mutations=24,releases=12),"whole fixed literal population")
  need(all(x["id"]==i and x["operation_selector"]==3 and x["operation"]=="mul" for i,x in enumerate(cases)),"closed ordered multiplication population")
  need(outer["cases"]==counts["cases"] and outer["events"]==counts["events"] and outer["backwards"]==counts["backwards"] and outer["genuine_saved_errors"]==counts["errors"] and outer["mutations"]==counts["mutations"] and outer["successful_backward_calls"]==188,"actual completed counts remain unchanged")
  reports={}
  for name,row in ledger["modules"].items():
   actual=read(name).decode();old=row["before"];new=row["after"]
   need(pin(old.encode())==row["before_pin"] and pin(new.encode())==row["after_pin"] and actual==new,"complete original and derived source: "+name)
   restored=new
   for e in reversed(row["edits"]):
    need(restored.count(e["new_text"])==1,"unique entire inverse edit");restored=restored.replace(e["new_text"],e["old_text"])
   need(restored==old,"whole original module exact")
   forward=old
   for e in row["edits"]:
    need(forward.count(e["old_text"])==1,"unique forward edit");forward=forward.replace(e["old_text"],e["new_text"])
   need(forward==new,"whole forward exact")
   oldtree=ast.parse(old);newtree=ast.parse(new);compile(new,name,"exec")
   od=definitions(oldtree);nd=definitions(newtree);need(od.keys()==nd.keys(),"complete definition census")
   changed=[k for k in od if od[k]!=nd[k]]
   need(changed==(["verify"] if name=="join_reports.py" else ["join_reference_events"]),"only explicitly scoped original function changed")
   need(len(calls(oldtree))==len(calls(newtree)),"all original guard call counts retained")
   if name=="physical_owner.py":
    need(od["Owner"]==nd["Owner"] and od["physical_expected"]==nd["physical_expected"],"complete physical Owner and expected descriptor unchanged")
   reports[name]=dict(before=row["before_pin"],after=row["after_pin"],edits=len(row["edits"]),whole_inverse_exact=True,whole_forward_exact=True,changed_functions=changed,unchanged_definitions=len(od)-len(changed),original_need_calls=len(calls(oldtree)),derived_need_calls=len(calls(newtree)),AST_compile=True,subject_module_imported=False)
  for name,old in before.items():need((root/name).read_bytes()==old,"all complete inputs reread")
  need(pin(Path(__file__).read_bytes())==c["checker"],"whole source-only checker")
  report=dict(status="PASS_SINGLEMUL80_DATA_READER_SOURCE_PREPARATION_ONLY",inputs={n:pin(b) for n,b in before.items()},modules=reports,population=counts,source_sha256=ledger["source_sha256"],native_sha256=ledger["native_sha256"],complete_report_reader_executed=False,physical_owner_reader_executed=False,restore_SPEC_and_actual_config_pending=True,subject_modules_imported=False,native_or_Torch_executed=False,numeric_or_physical_qualification_claimed=False,full_pytorch_rewrite_complete=False)
  b=encoded(report);(out/"report.json").write_bytes(b);need((out/"report.json").read_bytes()==b,"complete result reread");print(json.dumps({"status":report["status"],"report":pin(b)},sort_keys=True))
 except BaseException:
  import traceback
  (out/"failure.txt").write_text(traceback.format_exc());raise
if __name__=="__main__":main()
