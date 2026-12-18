"""Pure whole-source lineage checks for the offline division48 readback."""
import argparse,ast,hashlib,json
from pathlib import Path
ORIGINAL={
 "verify_physical.py":dict(bytes=30795,sha256="bd12462e910eeab2239196beae7ee87129cc26dbbe391fb486328c73fee13c9a"),
 "physical_owner.py":dict(bytes=13275,sha256="c84a4597f60db31cf3c53129d0a6f136fafd9d98493eda1e661010c337e99ffd"),
 "join_reports.py":dict(bytes=9331,sha256="ff8fb235c2a16bef81490ca49220a95fe5bca85598d6f58d5f7dea785bd0e759"),
 "restore_reports.py":dict(bytes=5010,sha256="8379b01221a5a54931d54d9cc0dc43b3f59e586b0b02f299067e293f992ea1d7")}
UNCHANGED={
 "verify_physical.py":["need","sha","pin","unique","parse","encode","read","write","safe_relative","valid_pin","census","frames","owner_bytes","historical_custody"],
 "physical_owner.py":["need","sha","Owner","physical_expected"],
 "join_reports.py":["pairs","parse","encode","same","integer_census","main"]}
def need(ok,why):
 if not ok:raise ValueError(why)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def definitions(text):
 tree=ast.parse(text)
 return {n.name:"\n".join(text.splitlines()[n.lineno-1:n.end_lineno])+"\n"
         for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 p=argparse.ArgumentParser();p.add_argument("--reader",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(not a.output.exists(),"fresh complete lineage result")
 raw=(a.reader/"whole-reader-inverses.json").read_bytes();ledger=json.loads(raw)
 transport_raw=(a.reader/"transport-whole-inverse.json").read_bytes();transport=json.loads(transport_raw)
 allrows=dict(ledger["module_inverses"])
 allrows["restore_reports.py"]={"original":transport["original"],"derived":transport["derived"],"whole_original_source":transport["original_source"],"edits":transport["replacements"]}
 results={};inputs={}
 for name,row in allrows.items():
  original=row["whole_original_source"];actual=(a.reader/name).read_bytes();inputs[name]=pin(actual)
  need(pin(original.encode())==row["original"]==ORIGINAL[name],"whole original source "+name)
  need(pin(actual)==row["derived"],"whole current source "+name)
  current=original
  for edit in row["edits"]:
   need(current.count(edit["before"])==edit["count"],"all exact forward replacements "+name)
   current=current.replace(edit["before"],edit["after"])
  need(current.encode()==actual,"entire forward source roundtrip "+name)
  restored=current
  for edit in reversed(row["edits"]):
   need(restored.count(edit["after"])==edit["count"],"all exact reverse replacements "+name)
   restored=restored.replace(edit["after"],edit["before"])
  need(restored==original,"entire inverse source equality "+name)
  old,new=definitions(original),definitions(current)
  required=list(old) if name=="restore_reports.py" else UNCHANGED[name]
  need(all(old[k]==new[k] for k in required),"all original complete unaffected functions/classes "+name)
  results[name]=dict(original=ORIGINAL[name],actual=pin(actual),whole_inverse_exact=True,
                    whole_roundtrip_exact=True,unchanged_complete_definitions=required,edits=len(row["edits"]))
 for name in ["control_frames.py"]:
  current=(a.reader/name).read_bytes();ast.parse(current);inputs[name]=pin(current)
 need((a.reader/"whole-reader-inverses.json").read_bytes()==raw and
      (a.reader/"transport-whole-inverse.json").read_bytes()==transport_raw,"complete ledgers reread")
 for name,want in inputs.items():need(pin((a.reader/name).read_bytes())==want,"complete current sources reread")
 report=dict(status="PASS_COMPLETE_OFFLINE_READER_SOURCE_INVERSES",inputs=inputs,
             complete_inverse_ledger=pin(raw),complete_transport_ledger=pin(transport_raw),modules=results,
             code_executed_from_reviewed_modules=False,native_Torch_or_replay_executed=False,
             source_lineage_to_other_runtime_images_transferred=False)
 data=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
 a.output.write_bytes(data);need(a.output.read_bytes()==data,"whole output reread")
 print(json.dumps(dict(status=report["status"],modules=len(results),report=pin(data)),sort_keys=True))
if __name__=="__main__":main()
