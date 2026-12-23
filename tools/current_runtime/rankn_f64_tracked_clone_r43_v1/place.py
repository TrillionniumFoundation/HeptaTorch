#!/usr/bin/env python3
"""Place complete functions without changing their bytes or the original limits."""
import argparse,copy,hashlib,json,os,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
LOW=("header","selected","reserved_fields","core_structure","owner_census","copy_structure")
MOVES={"typedclone2711_child_view_unsupported":("alpha_f64_partition_r39_v1","numeric_capacity_partition_r40_v1"),"rankn_index_select_bool_mode":("alpha_f64_partition_r39_v1","scan3920v1_13"),"ranknmmad3128_audit_f64":("scan3920v1_04","scan3920v1_11")}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 p=argparse.ArgumentParser();p.add_argument("--basis",type=Path,required=True);a=p.parse_args();assert a.basis.is_absolute()
 raw=(HERE/"PATCH.json").read_bytes();assert pin(raw)["sha256"]=="bc326d94dc49c7cb3f1ce3e19fa6c2e0495558de77136ee1485b769de55f3287";old=json.loads(raw);new=copy.deepcopy(old)
 b=a.basis/"tools/current_runtime/build.py";br=b.read_bytes();assert pin(br)["sha256"]=="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
 B=types.ModuleType("fixed_builder");B.__file__=str(b);exec(compile(br,str(b),"exec"),B.__dict__)
 sr=a.basis/"tools/current_runtime/source";m=json.loads((sr/"manifest.json").read_bytes())
 def read(p,h):
  data=p.read_bytes();assert pin(data)["sha256"]==h;return data
 runtime,units,_=B.check_sources(m,sr,read);assert pin(runtime)["sha256"]==old["basis_runtime_sha256"]
 defs=B.parse_source(runtime)["definitions"];owners={n:e["name"]for e,raw,up in units for n in up["definitions"]};changes={}
 for suffix in LOW:
  n="r43_f64_clone_"+suffix;assert old["functions"][n]["before"]is None
  changes[n]={"before":new["functions"][n]["owner"],"after":"numeric_capacity_partition_r40_v1"};new["functions"][n]["owner"]="numeric_capacity_partition_r40_v1"
 new["moves"]={n:{"before":x,"after":y}for n,(x,y)in MOVES.items()};moved={}
 for n,(x,y)in MOVES.items():
  assert owners[n]==x;moved[n]={"body_pin":pin(defs[n]),"original_owner":x,"new_owner":y,"body_delta":n in old["changed_functions"]}
 restored=copy.deepcopy(new);restored["moves"]={}
 for n,item in changes.items():restored["functions"][n]["owner"]=item["before"]
 assert restored==old;newraw=enc(new);put(HERE/"PATCH_PLACED.json",newraw)
 report={"status":"PASS_PLACEMENT_PLAN_ONLY","basis":pin(runtime),"before":pin(raw),"after":pin(newraw),"new_function_owner_changes":changes,"whole_function_moves":moved,"all_function_payload_paths_and_pins_unchanged":True,"aggregate_runtime_unchanged":old["expected_target_runtime"]==new["expected_target_runtime"],"whole_patch_object_inverse":True,"instruction_and_signature_limits_unchanged":B.LIMITS,"qualified":False}
 put(HERE/"PLACEMENT_DERIVATION.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
