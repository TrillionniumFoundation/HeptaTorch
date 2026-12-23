#!/usr/bin/env python3
"""Apply or reverse exactly the declared R3 source admission over the full frozen basis."""
import argparse,copy,json,os,shutil,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parent))
import common as c
import frozen_io as f
P=Path(__file__).absolute().parent
def data(path,pin=None):return c.parse(c.read(path,pin)[0])
def write_target(path,raw,mode,new):
 path=c.direct(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb"if new else"wb")as out:
  c.need(out.write(raw)==len(raw),"entire transformed source write");out.flush();os.fsync(out.fileno())
 path.chmod(mode);c.need(c.read(path,watch=False)[0]==raw,"whole transformed source readback")
def main():
 c.guard();p=argparse.ArgumentParser(allow_abbrev=False)
 for name in("basis","output","report","materials"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--inputs-sha256",required=True);p.add_argument("--reverse",action="store_true");a=p.parse_args()
 index=c.index(P,a.inputs_sha256);contract=data(P/"source/CONTRACT.json",index["files"]["source/CONTRACT.json"])
 c.need(contract["schema"]=="heptatorch.r3-resource.full-source-transform.r40.v1"and contract["new_files"]==40 and contract["whole_existing_files_changed"]==3,"fixed exact R3 transform")
 materials=c.direct(a.materials)
 maps={}
 for key in("basis","target"):
  row=contract[key];maps[key]=data(materials/c.relative(row["record"]),row);c.need(len(maps[key])==row["files"],"full frozen source denominator")
 added=contract["added"];changed=contract["changed"]
 c.need(len(added)==40 and len(changed)==3 and set(maps["target"])-set(maps["basis"])==set(added)and not set(maps["basis"])-set(maps["target"]),"exact new40 source membership")
 c.need({k for k in maps["basis"]if maps["basis"][k]!=maps["target"][k]}==set(changed),"exact three full existing file changes")
 payload={}
 for rel,row in changed.items():
  for side in("before","after"):
   item=row[side];raw=c.read(P/c.relative(item["package_path"]),item)[0];payload[rel,side]=raw
   c.need({k:item[k]for k in("bytes","sha256","mode")}==maps["basis"if side=="before"else"target"][rel],"complete declared source pin")
 for rel,row in added.items():
  payload[rel,"added"]=c.read(P/c.relative(row["package_path"]),row)[0]
  c.need({k:row[k]for k in("bytes","sha256","mode")}==maps["target"][rel],"complete added source pin")
 adapter="tests/current_runtime_resources/adapter.py";ledger="tools/current_runtime/successor_admission/derivations.json";config="tools/current_runtime/successor_admission/run-config.json"
 deriv=data(P/"source/ADAPTER_DERIVATION.json")
 original=payload[adapter,"before"];current=payload[adapter,"after"];inverse=current
 for edit in reversed(deriv["edits"]):
  old,new=edit["before"].encode(),edit["after"].encode();c.need(edit["count"]==inverse.count(new)==1,"one exact full-method inverse");inverse=inverse.replace(new,old,1)
 c.need(inverse==original and not deriv["original_native_recipe_changed"]and not deriv["original_numeric_budget_changed"]and not deriv["original_owner_and_wire_assertions_changed"],"whole original adapter restored; all numerical and owner tests retained")
 d=c.parse(payload[ledger,"before"]);row=d["files"][adapter]
 c.need(row["derived_sha256"]==c.sha(original),"original complete observer derivation")
 row["stages"].append(dict(original_sha256=c.sha(original),derived_sha256=c.sha(current),replacements=[dict(before=e["before"],after=e["after"],count=e["count"])for e in deriv["edits"]],label="complete independently executed original R3 allocation domain"))
 row["derived_sha256"]=c.sha(current)
 c.need(c.encoded(d)==payload[ledger,"after"],"entire ledger has only the exact one additional stage")
 cfg=c.parse(payload[config,"before"]);cfg["derivations_sha256"]=c.sha(payload[ledger,"after"])
 for rel in list(cfg["helper_inputs"]):cfg["helper_inputs"][rel]=maps["target"][rel]["sha256"]
 for rel in added:cfg["helper_inputs"][rel]=maps["target"][rel]["sha256"]
 c.need(c.encoded(cfg)==payload[config,"after"],"entire source configuration differs only by exact helper/ledger inputs")
 basis=c.direct(a.basis);out=c.direct(a.output);report=c.direct(a.report)
 c.need(not out.exists()and out.parent.is_dir()and not report.exists()and report.parent.is_dir(),"fresh isolated output and report")
 c.need(not out.is_relative_to(basis)and not report.is_relative_to(basis)and not report.is_relative_to(out),"all outputs outside immutable basis")
 first="target"if a.reverse else"basis";second="basis"if a.reverse else"target"
 before=f.inventory(basis);f.exact(before,maps[first]);bp=c.put(report.with_name(report.stem+"-basis-before.json"),c.encoded(before))
 shutil.copytree(basis,out,copy_function=shutil.copy2)
 f.exact(f.inventory(out),maps[first])
 for rel,row in changed.items():
  side="before"if a.reverse else"after";write_target(out/c.relative(rel),payload[rel,side],row[side]["mode"],False)
 for rel,row in added.items():
  path=out/c.relative(rel)
  if a.reverse:
   f.stable(path,maps["target"][rel]);path.unlink()
  else:write_target(path,payload[rel,"added"],row["mode"],True)
 produced=f.inventory(out);f.exact(produced,maps[second]);op=c.put(report.with_name(report.stem+"-output-inventory.json"),c.encoded(produced))
 after=f.inventory(basis);c.need(after==before,"all original input membership, bytes and nine fields unchanged");ap=c.put(report.with_name(report.stem+"-basis-after.json"),c.encoded(after))
 c.unchanged()
 result=dict(schema="heptatorch.r3-resource.full-source-transform-result.r40.v1",status="PASS_COMPLETE_SOURCE_REVERSE"if a.reverse else"PASS_COMPLETE_SOURCE_FORWARD",reverse=a.reverse,input_files=len(before),output_files=len(produced),declared_existing_changes=3,declared_added_files=40,
 input_inventory=bp,input_inventory_after=ap,output_inventory=op,entire_source_membership_bytes_modes_exact=True,all_input_nine_fields_unchanged=True,whole_adapter_ledger_configuration_inverse=True,
 native_executed=False,all_resource7_qualified=False,full_pytorch_rewrite_complete=False)
 pin=c.put(report,c.encoded(result));print(c.encoded({"status":result["status"],"report":pin}).decode(),end="",flush=True)
if __name__=="__main__":main()
