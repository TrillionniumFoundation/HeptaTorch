#!/usr/bin/env python3
"""Whole-source inverse admission for the independent completed-reference160 reader."""
import argparse,ast,hashlib,json,sys
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated source-only admission")
 root=a.root;basis=(root/"inputs/basis-reference80-reader.py").read_bytes();source=(root/"readback.py").read_bytes();inverse_raw=(root/"whole-reader-inverse.json").read_bytes();inverse=json.loads(inverse_raw)
 need(pin(basis)==inverse["original"] and pin(source)==inverse["effective"] and inverse["original_source"].encode()==basis,"complete original and new reader pins")
 forward=basis.decode()
 for e in inverse["edits"]:
  need(forward.count(e["before"])==e["count"],"whole forward occurrence "+e["label"]);forward=forward.replace(e["before"],e["after"])
 need(forward.encode()==source,"all whole reader forward bytes")
 restored=source.decode()
 for e in reversed(inverse["edits"]):
  need(restored.count(e["after"])==e["count"],"whole inverse occurrence "+e["label"]);restored=restored.replace(e["after"],e["before"])
 need(restored.encode()==basis,"all whole original reader bytes restored")
 old=ast.parse(basis);new=ast.parse(source)
 old_helpers={n.name:ast.get_source_segment(basis.decode(),n) for n in old.body if isinstance(n,ast.FunctionDef) and n.name!="main"}
 new_helpers={n.name:ast.get_source_segment(source.decode(),n) for n in new.body if isinstance(n,ast.FunctionDef)}
 need(all(new_helpers.get(n)==body for n,body in old_helpers.items()),"every complete original pure helper remains byte-identical")
 added=set(new_helpers)-set(old_helpers)-{"main"};need(added=={"reconstruct_transport","retired_reference_addresses"},"only two declared additional pure data helpers")
 config=(root/"reader-config.json").read_bytes();assign=[n for n in new.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=="INPUT_PIN" for x in n.targets)]
 need(len(assign)==1 and ast.literal_eval(assign[0].value)==pin(config),"complete fixed input configuration")
 c=json.loads(config);input_pins={}
 for name,row in c["frozen_records"].items():
  raw=Path(row["path"]).read_bytes();need(pin(raw)==row["pin"],"complete frozen record "+name);input_pins[name]=pin(raw)
 for descriptor in c["transports"].values():
  for row in descriptor["parts"]:
   raw=Path(row["path"]).read_bytes();need(pin(raw)==row["pin"],"entire original frozen transport response");input_pins[row["path"]]=pin(raw)
 need((root/"readback.py").read_bytes()==source and (root/"whole-reader-inverse.json").read_bytes()==inverse_raw and (root/"inputs/basis-reference80-reader.py").read_bytes()==basis,"all whole source inputs unchanged")
 report=dict(status="PASS_WHOLE_REFERENCE160_READER_SOURCE_INVERSE_AND_HELPERS",source=pin(source),basis=pin(basis),whole_inverse=pin(inverse_raw),edits=[dict(label=e["label"],count=e["count"]) for e in inverse["edits"]],all_whole_forward_inverse_bytes_equal=True,original_helpers={n:pin(v.encode()) for n,v in old_helpers.items()},added_pure_helpers=sorted(added),configuration=pin(config),inputs=input_pins,subject_modules_executed=False,numeric_or_reference_qualification_granted=False)
 raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();need(not a.output.exists(),"fresh source admission report");a.output.write_bytes(raw)
 print(json.dumps(dict(status=report["status"],report=pin(raw),original_helpers=len(old_helpers),whole_edits=len(inverse["edits"])),sort_keys=True),flush=True)
if __name__=="__main__":main()
