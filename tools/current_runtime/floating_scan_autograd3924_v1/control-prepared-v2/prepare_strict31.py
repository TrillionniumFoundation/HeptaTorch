"""Bind the unchanged strict31 checks to the exact integrated source and actual projection."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
ROOT=Path("/tmp/HeptaTorch-scan3924-native-H-v2")
SOURCE=Path("/tmp/HeptaTorch-scanad3924-common-graph-H-v2")
OLD=Path("/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/projection-package")
BASE=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis")
HERE=Path(__file__).resolve().parent
SOURCE_INDEX={"bytes":1385,"sha256":"eee8668c71263bb4e8d4b24eae0a29191e91ec1e2e5daaa09b78a06eabf96943"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
inputs={}
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"ordinary complete source input")
 b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,"stable complete source input")
 if want is not None:need(pin(b)==want,"whole input pin "+str(p))
 row=dict(**pin(b),identity=ident(s));need(str(p)not in inputs or inputs[str(p)]==row,"unchanged complete source input");inputs[str(p)]=row;return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete output readback")
def mod(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original checked interpreter");os.umask(0o022)
 basis=read(HERE/"basis-independent31-check.py",dict(bytes=9844,sha256="8e9eb32659c0cc7082c9192618b48dfa36370eef9739bff56d199b2c14615f65"))
 source_index_raw=read(SOURCE/"source/source-index.json",SOURCE_INDEX);source_index=json.loads(source_index_raw)
 source_files={n:read(SOURCE/"source"/n,w)for n,w in source_index["files"].items()}
 sr=json.loads(read(SOURCE/"generated/report.json"))
 need(sr["status"]=="PASS_COMPLETE_PUBLIC_GRAPH_SOURCE_ONLY"and sr["functions"]==3924 and sr["complete_parent_inverse"]and sr["complete_private_math_inverse"],"actual integrated complete source gate")
 full=read(SOURCE/"generated/aggregate.hepta",sr["source"])
 old_lock_raw=read(OLD/"source-lock.json",dict(bytes=2889,sha256="b46e3ea51ea0bf5eebda5e64417db0beadd608b3401f47caa67df7786d2b7974"));old_lock=json.loads(old_lock_raw)
 need(len(old_lock["files"])==13,"complete original projection package")
 old_files={r["path"]:read(OLD/r["path"],{k:r[k]for k in("bytes","sha256")})for r in old_lock["files"]}
 package=ROOT/"projection-package"
 need({p.name for p in package.iterdir()}==set(old_files)|{"source-lock.json"},"closed complete successor projection package")
 for n,b in old_files.items():
  if n!="policy.json":need(read(package/n)==b,"all12 original projection programs unchanged")
 D=mod(OLD/"basis-build-portable.py","scan3924_strict_template_original_builder")
 G=mod(OLD/"basis-project.py","scan3924_strict_template_original_graph")
 policy=json.loads(old_files["policy.json"]);frozen=BASE/"package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1"
 owners=read(frozen/"owners.hepta",policy["owners"]);rng=read(frozen/"rng03.hepta",policy["rng03"])
 modules,definitions,edges,roots,reached=G.graph(D,full,owners,rng)
 calculated=full[:full.index(b"fn ")]+b"".join(b for n,b in modules["core"]["definitions"].items()if("core",n)in reached)
 original=read(ROOT/"reachable/original-project/aggregate.hepta");need(original==calculated,"whole original reachability projection recomputed")
 projected=read(ROOT/"reachable/aggregate.hepta")
 counts=[D.parse_source(b)["functions"]for b in(full,original,projected)]
 need(counts[0]==3924 and counts[2]>=counts[1],"complete actual function censuses")
 expected=json.loads(old_files["policy.json"]);expected["source"]={**pin(full),"functions":counts[0]};expected["original_projection"]={**pin(original),"functions":counts[1]}
 policy_raw=read(package/"policy.json");need(policy_raw==js(expected),"entire original policy with only two source identity fields")
 lock_raw=read(package/"source-lock.json");lock=json.loads(old_lock_raw);row=next(r for r in lock["files"]if r["path"]=="policy.json")
 row.update(**pin(policy_raw),git_blob=hashlib.sha1(b"blob "+str(len(policy_raw)).encode()+b"\0"+policy_raw).hexdigest())
 need(js(lock)==lock_raw,"entire original projection lock derivation")
 need(len(json.loads(read(ROOT/"original-partition/manifest.json"))["units"])==32,"complete preserved original32 partition")
 code=basis.decode();edits=[]
 def replace(old,new):
  nonlocal code
  count=code.count(old);need(count>0 and old!=new,"source template edit exists")
  code=code.replace(old,new);edits.append(dict(before=old,after=new,occurrences=count))
 replace("/tmp/HeptaTorch-scan3920-native-H-v1",str(ROOT))
 replace("/tmp/HeptaTorch-scanad3920-common-graph-H-v1",str(SOURCE))
 replace("851f2a67693c196af283caa72d8afdd0d96ad17e2c937d75c9dd7ae6b806e9b6",pin(lock_raw)["sha256"])
 for old,n,b in [
  ('dict(bytes=12840896,sha256="ad05696fb4ec1e0f7908d2d8a9eb7c8f62d7a8c353a3b96df90000f8cc2c2588")',"full",full),
  ('dict(bytes=11692533,sha256="a58c579f19b48bb9df4e4492c54ce3f018e174e8bf873c9bf27588de52a76984")',"original",original),
  ('dict(bytes=11699917,sha256="73f9fc8fab5c74dad2ba6f11bfe2fb26a2cb56d43a367d9d8195b765b5f86045")',"projected",projected)]:
  replace(old,'dict(bytes='+str(len(b))+',sha256="'+pin(b)["sha256"]+'")')
 for old,new in [("full3920","full3924"),("original3714","original"+str(counts[1])),("retained3716","retained"+str(counts[2])),("==[3920,3714,3716]","=="+str(counts).replace(" ","")),("len(authored)==72 and len(hooks)==15","len(authored)==78 and len(hooks)==17"),("whole72 and exact15 public hooks","whole78 and exact17 public hooks"),("all other3830 originals unchanged","all other3828 originals unchanged"),("unchanged_parent_functions=3830","unchanged_parent_functions=3828"),("PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SCAN3920","PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SCAN3924_V2")]:replace(old,new)
 replace('ix=json.loads(read(SOURCE/"source/source-index.json"))','ix=json.loads(read(SOURCE/"source/source-index.json",'+repr(SOURCE_INDEX)+'))')
 old_math=' mathraw=read(Path("/tmp/HeptaTorch-cumsum63321-private-source-H-v1/generated/functions.hepta"),dict(bytes=61645,sha256="8acffd7fbfb36d776fe89aa83f53fe5adb27f7da38c965baa16ac152665ccc33"))'
 new_math=''' math_original=read(Path("/tmp/HeptaTorch-cumsum63321-private-source-H-v1/generated/functions.hepta"),dict(bytes=61645,sha256="8acffd7fbfb36d776fe89aa83f53fe5adb27f7da38c965baa16ac152665ccc33"))
 need(math_original==source_files["math-before.hepta"],"entire original18 private math source")
 mathraw=source_files["math-after.hepta"];mi=json.loads(source_files["math-inverse.json"]);mb=C.functions(math_original);ma=C.functions(mathraw);name=mi["function"]
 need(name=="cumprodad3845_lane"and list(mb)==list(ma)and len(mb)==len(ma)==18,"complete original18 math census")
 need(pin(math_original)==mi["complete_functions_before"]and pin(mathraw)==mi["complete_functions_after"]and pin(mb[name])==mi["before"]and pin(ma[name])==mi["after"],"all complete math pins")
 old_call=mi["edit"]["old"].encode();new_call=mi["edit"]["new"].encode()
 need(mb[name].count(old_call)==ma[name].count(new_call)==mi["edit"]["occurrences"]==1,"single mathematical operand order")
 need(mb[name].replace(old_call,new_call,1)==ma[name]and ma[name].replace(new_call,old_call,1)==mb[name],"whole mathematical body inverse")
 need(math_original.count(mb[name])==mathraw.count(ma[name])==1 and math_original.replace(mb[name],ma[name],1)==mathraw and mathraw.replace(ma[name],mb[name],1)==math_original,"entire private math module inverse")
 need([n for n in mb if mb[n]!=ma[n]]==[name],"all17 other math functions unchanged")'''
 replace(old_math,new_math)
 replace('complete3845_parent_inverse=True,complete_body_inverses=','complete3845_parent_inverse=True,complete_private_math_inverse=True,changed_private_math_functions=["cumprodad3845_lane"],complete_body_inverses=')
 recovered=code
 for e in reversed(edits):
  need(recovered.count(e["after"])==e["occurrences"],"unique complete template inverse");recovered=recovered.replace(e["after"],e["before"])
 need(recovered.encode()==basis,"entire original independent31 checker recovered")
 compile(code,str(ROOT/"strict31-package/check.py"),"exec")
 output=ROOT/"strict31-package";output.mkdir(exist_ok=False)
 save(output/"check.py",code.encode());save(output/"basis-independent31-check.py",basis)
 proof=dict(schema="heptatorch.scan3924.actual-input-strict31-template.v2",status="PASS_CHECKER_PREPARATION_ONLY",basis=pin(basis),derived=pin(code.encode()),edits=edits,whole_basis_inverse=True,source=pin(full),source_index=SOURCE_INDEX,original_projection=pin(original),projected=pin(projected),projection_lock=pin(lock_raw),complete_function_counts=counts,original31_limit_unchanged=True,original14_native_limits_unchanged=True,all_original_unit_inverse_checks_retained=True,native_executed=False,public31_candidate_qualified=False)
 for p,r in list(inputs.items()):read(p,{k:r[k]for k in("bytes","sha256")})
 proof.update(inputs=inputs,all_inputs_unchanged=True);save(output/"whole-inverse.json",js(proof))
 print(json.dumps({k:proof[k]for k in("status","derived","source","projected","complete_function_counts")},sort_keys=True),flush=True)
if __name__=="__main__":main()
