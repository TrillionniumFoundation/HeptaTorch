#!/usr/bin/env python3
"""Create-only portable own1347 + external49 source composition; execute no native."""
from pathlib import Path
import hashlib,json,re,stat,types,subprocess,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"; C=B/"continuation-inputs"
O=B/"scope-rankn1347-vs-external1110-audit-v1"
SN=O/"git-snapshot/tools/current_runtime"
OWN=B/"tensor-rankn-geometry-draft-v1/source-v2"
Q=R/"tools/current_runtime/tensor_rankn_unified1396_v2"
D=B/"tensor-rankn-unified1396-draft-v2"
S=D/"source-v1"
OWN_SHA="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94"
EXT_SHA="ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8"
BASE_EXT="085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e"
COMMON="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
TARGET="1110ffa8ef60523d25792768381390ec83fb693f"
INPUTS={}
def need(x,m):
 if not x:raise ValueError(m)
def sha(r):return hashlib.sha256(r).hexdigest()
def jbytes(o):return (json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def stable(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link "+str(p))
 r=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z) and len(r)==a.st_size and (pin is None or sha(r)==pin),"stable pinned "+str(p))
 need(str(p)not in INPUTS or INPUTS[str(p)]["sha256"]==sha(r),"one original "+str(p))
 INPUTS[str(p)]={"bytes":len(r),"sha256":sha(r),"mode":oct(stat.S_IMODE(a.st_mode))}
 return r
def pin(p):
 r=stable(p);return dict(path=str(p),**INPUTS[str(p)])
def put(p,r):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(r)
 p.chmod(0o644)
 return {"path":str(p),"bytes":len(r),"sha256":sha(r),"mode":"0o644"}
def funcs(r):
 ms=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",r,re.M))
 out={m[1].decode():m[0]for m in ms}
 need(len(out)==len(ms)==len(re.findall(rb"^fn ",r,re.M)),"complete unique functions")
 return out
need(not Q.exists() and not D.exists(),"new independent directories required")
Q.mkdir(parents=True);S.mkdir(parents=True)
own=stable(OWN/"aggregate.hepta",OWN_SHA)
ext=stable(O/"sources/rankn_i64_empty_layout_v1.hepta",EXT_SHA)
before,final=funcs(own),funcs(ext)
names=[n for n in final if n not in before and n!="rankn_copy_same_buffer_bytes"]
need(len(before)==1347 and len(final)==1396 and len(names)==49,"fixed populations")
layout_before=final["rankn_i64_default_layout"]
old_call=b'"function":"rankn_copy_same_buffer_bytes"';new_call=b'"function":"rankn_copy_within_owner"'
need(layout_before.count(old_call)==1,"exact sole added-body helper call")
layout_after=layout_before.replace(old_call,new_call,1)
additions={n:(layout_after if n=="rankn_i64_default_layout"else final[n])for n in names}
candidate=own.replace(before["command"],final["command"],1)+b"".join(additions[n]for n in names)
initial_candidate=own.replace(before["command"],final["command"],1)+b"".join(final[n]for n in names)
need(sha(initial_candidate)=="dba6d3e2333497f09d6277c00dd110a9d972bf934c56432fefdc47370d21de59","preserved failedv1 complete source")
need(candidate.replace(layout_after,layout_before,1)==initial_candidate,"whole failed-v1 inverse")
new=funcs(candidate)
need(len(new)==1396 and sorted(n for n in before if before[n]!=new[n])==["command"],"own1346 exact body preservation")
need(set(new)-set(before)==set(names),"only external49 additions")
need(candidate.replace(layout_after,layout_before,1).replace(before["rankn_copy_contiguous"],final["rankn_copy_contiguous"],1).replace(before["rankn_copy_within_owner"],final["rankn_copy_same_buffer_bytes"],1)==ext,"whole external1396 exact inverse")
# All inputs are complete physical originals. Local paths execute without B or Git.
local={};origins={}
def atom(path,raw,origin):
 need(path not in local,"unique local atom "+path)
 put(Q/path,raw);local[path]=sha(raw);origins[path]=origin
def copy(path,p,pin=None):
 raw=stable(p,pin);atom(path,raw,dict(path=str(p),**INPUTS[str(p)]));return raw
copy("parents/own1347.hepta",OWN/"aggregate.hepta",OWN_SHA)
copy("origins/own-source-contract.json",OWN/"source-contract.json","6e52f621edd06af62893e73c03b4356310fd977492b64c58900fa7e21ec3e0e9")
copy("origins/own-project.py",OWN/"project.py","d80b5a23317b74058e9dd5d72228af9d8efa51eb03d7cb6b6b0802e5821afcbd")
copy("origins/installer-v1.py",C/"prepare-rankn-unified1396-portable-source-v1.py","aa214c241070ddcd9d3ab27f1221a32bb840d9c6d76a9df1171ce86e9085c8eb")
copy("origins/installer-v2.py",Path(__file__))
copy("origins/installer-v2-whole-inverse.json",C/"prepare-rankn-unified1396-portable-source-v2-derivation.json")
copy("origins/failed-v1-unresolved-calls.json",B/"tensor-rankn-unified1396-draft-v1/initial-source-unresolved-calls-v1.json","6cddfb75fadaac6ae652a36087904de54b62e3a6a3b9df272a973153a820065b")
copy("origins/own-PROTOCOL.md",OWN/"PROTOCOL.md","da02522333ece3af8e74020301c986099bfeb7a525a3bc8fb26635b1e0a743e5")
comparison=json.loads(stable(O/"whole-source-comparison-report-v3.json","269f54ad98689d6b652dca33bd69fc7702e9eaa50369b2299d55f161009b11ca"))
copy("origins/whole-source-comparison-report.json",O/"whole-source-comparison-report-v3.json")
copy("origins/whole1347-alpha-and-symbol-bridge.json",O/"whole1347-alpha-and-symbol-bridge.json","3a6321287038ce5009a11989757f7bb31e1ed15c51d93d748281e24e2053346f")
atom("before/command.hepta",before["command"],{"source_sha256":OWN_SHA,"function":"command"})
atom("after/command.hepta",final["command"],{"source_sha256":EXT_SHA,"function":"command"})
for n in names:atom("added/"+n+".hepta",additions[n],{"source_sha256":EXT_SHA,"original_body_sha256":sha(final[n]),"function":n,"git_commit":TARGET,"sole_callee_name_normalized":n=="rankn_i64_default_layout"})
atom("bridge/own-compatible-layout.hepta",layout_after,{"original_source_sha256":EXT_SHA,"sole_callee_rename":True})
atom("bridge/external-layout.hepta",layout_before,{"source_sha256":EXT_SHA,"function":"rankn_i64_default_layout"})
for n,o,e in (("helper",before["rankn_copy_within_owner"],final["rankn_copy_same_buffer_bytes"]),("copy",before["rankn_copy_contiguous"],final["rankn_copy_contiguous"])):
 atom("bridge/own-"+n+".hepta",o,{"source_sha256":OWN_SHA})
 atom("bridge/external-"+n+".hepta",e,{"source_sha256":EXT_SHA})
oc=json.loads(stable(OWN/"source-contract.json"))
own_inverse={"changed":oc["changed_previous_functions"],"added":oc["added_previous_functions"],"parent_sha256":COMMON,"own_sha256":OWN_SHA}
for sub,fn in [("before",n)for n in own_inverse["changed"]]+[("after",n)for n in own_inverse["changed"]]+[("added",n)for n in own_inverse["added"]]:
 copy("own-inverse/"+sub+"/"+fn+".hepta",OWN/sub/(fn+".hepta"),oc["local_inputs"][sub+"/"+fn+".hepta"])
external_inverse=[]
for row in comparison["reverse_chain"]:
 layer=row["layer"];changed=row["replaced_function"];m={"name":layer,"changed":changed,"from_sha256":row["from_sha256"],"to_sha256":row["to_sha256"],"added":[x["name"]for x in row["removed_ordered_complete_bodies"]]}
 external_inverse.append(m)
 for sub,fn in [("before",changed),("after",changed)]+[("added",n)for n in m["added"]]:
  copy("external-inverse/"+layer+"/"+sub+"/"+fn+".hepta",SN/layer/sub/(fn+".hepta"))
 copy("origins/"+layer+"/compose.py",SN/layer/"compose.py")
for n in ("build_portable.py","partition_portable.py","rng03.hepta","owners.hepta"):
 copy(n,SN/"integrated_is_set_to1317_v1"/n)
copy("alpha.py",R/"tools/current_runtime/integrated_activation1119_ssa/alpha.py","0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80")
# Preserve full inspect body behind the harmless constant152, and prove no outer dispatch compares it.
inspect=final["dtype_original_inspect_command"]
atom("origins/opcode152-literal-inspect.hepta",inspect,{"source_sha256":EXT_SHA})
lines=inspect.decode().splitlines()
constant_context=[]
for i,line in enumerate(lines):
 if '{"value":152}'in line:constant_context.append({"line":i+1,"context":lines[max(0,i-2):min(len(lines),i+5)]})
dispatch_names=[n for n in final if "command"in n]
opcode_context={"literal_matches":[{"function":"dtype_original_inspect_command","contexts":constant_context}],"all_command_named_functions":dispatch_names,"claim":"152 is an inspect payload field offset, not a top-level dispatch opcode; the complete matching body is preserved."}
atom("opcode152-census.json",jbytes(opcode_context),{"source_sha256":EXT_SHA})
derivation={"schema":"heptatorch.rankn-unified1396.complete-source-derivation.v1","own_source_sha256":OWN_SHA,"external_source_sha256":EXT_SHA,"source_sha256":sha(candidate),"functions":1396,"changed_own_functions":["command"],"own_unchanged_functions":1346,"ordered_added_functions":names,"external48_complete_added_bodies_unchanged":True,"normalized_added_function":"rankn_i64_default_layout","single_callee_before":"rankn_copy_same_buffer_bytes","single_callee_after":"rankn_copy_within_owner","preserved_failed_v1_source_sha256":sha(initial_candidate),"own_inverse":own_inverse,"external_inverse":external_inverse,"external_base_sha256":BASE_EXT,"external_commit":TARGET,"bridge_binding_names":{"s":"src","s_loop":"src_loop","s_byte":"src_byte"},"external_qualification_transferred":False,"native_executed":False}
atom("source-derivation.json",jbytes(derivation),{"constructed_from_complete_bytes":True})
atom("source-origins.json",jbytes(origins),{"whole_input_custody":True})
project_template=r'''#!/usr/bin/env python3
"""Portable whole-byte unification of own1347 core and external49 bodies."""
from pathlib import Path
import argparse,hashlib,json,re,stat
HERE=Path(__file__).resolve().parent
CONFIG=__CONFIG__
SOURCE=CONFIG["source_sha256"]
PARENT_SHA=CONFIG["own_source_sha256"]
EXTERNAL_SHA=CONFIG["external_source_sha256"]
ADDED=CONFIG["added"]
CHANGED=["command"]
ATOMS=CONFIG["atoms"]
def require(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stable(path,expected=None):
 path=Path(path).absolute()
 for q in (path,*path.parents):require(not q.is_symlink(),"no symlink source "+str(path))
 a=path.lstat();require(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single regular source "+str(path))
 raw=path.read_bytes();z=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 require(key(a)==key(z) and len(raw)==a.st_size and (expected is None or sha(raw)==expected),"stable whole input "+str(path))
 return raw
def functions(raw):
 rows=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",raw,re.M))
 result={m[1].decode():m[0]for m in rows}
 require(len(rows)==len(result)==len(re.findall(rb"^fn ",raw,re.M)),"whole unique function population")
 return result
def atoms(bind=None):
 values={}
 for name,pin in ATOMS.items():
  raw=stable(HERE/name,pin)
  if bind is not None:require(bind(HERE/name,pin)==raw,"complete outer input binding")
  values[name]=raw
 return values
def one(raw,before,after,label):
 require(raw.count(before)==1,"unique whole replaced body "+label)
 return raw.replace(before,after,1)
def own_inverse(candidate,a):
 require(type(candidate)is bytes,"whole candidate bytes")
 tail=b"".join(a["added/"+n+".hepta"]for n in ADDED)
 require(candidate.endswith(tail),"complete ordered external49 suffix")
 parent=one(candidate[:-len(tail)],a["after/command.hepta"],a["before/command.hepta"],"command")
 require(sha(parent)==PARENT_SHA and parent==a["parents/own1347.hepta"],"entire own1347 inverse")
 old,new=functions(parent),functions(candidate)
 require(len(old)==1347 and len(new)==1396 and set(new)-set(old)==set(ADDED),"exact populations")
 require([n for n in old if old[n]!=new[n]]==CHANGED,"all1346 original bodies unchanged")
 alias="rankn_i64_reduce_previous_command"
 require(new[alias]==old["command"].replace(b"fn command(",("fn "+alias+"(").encode(),1),"complete original command preserved by alias")
 return parent
def external_inverse(candidate,a):
 own_inverse(candidate,a)
 external=one(candidate,a["bridge/own-compatible-layout.hepta"],a["bridge/external-layout.hepta"],"one added-body callee name")
 external=one(external,a["bridge/own-copy.hepta"],a["bridge/external-copy.hepta"],"copy symbol bridge")
 external=one(external,a["bridge/own-helper.hepta"],a["bridge/external-helper.hepta"],"copy binding bridge")
 require(sha(external)==EXTERNAL_SHA,"entire external1396 source recovered")
 d=json.loads(a["source-derivation.json"]);current=external
 for row in d["external_inverse"]:
  base="external-inverse/"+row["name"]+"/"
  require(sha(current)==row["from_sha256"],"complete external layer identity")
  tail=b"".join(a[base+"added/"+n+".hepta"]for n in row["added"])
  require(current.endswith(tail),"whole external layer suffix")
  current=one(current[:-len(tail)],a[base+"after/"+row["changed"]+".hepta"],a[base+"before/"+row["changed"]+".hepta"],row["name"])
  require(sha(current)==row["to_sha256"],"complete external parent inverse")
 require(sha(current)==d["external_base_sha256"],"exact original external1347")
 current=one(current,a["bridge/external-copy.hepta"],a["bridge/own-copy.hepta"],"inverse copy bridge")
 current=one(current,a["bridge/external-helper.hepta"],a["bridge/own-helper.hepta"],"inverse helper bridge")
 require(current==a["parents/own1347.hepta"],"both full ancestry chains meet at own1347")
 return external
def common_inverse(parent,a):
 d=json.loads(a["source-derivation.json"])["own_inverse"]
 tail=b"".join(a["own-inverse/added/"+n+".hepta"]for n in d["added"])
 require(parent.endswith(tail),"whole own30 suffix")
 result=parent[:-len(tail)]
 for n in d["changed"]:
  result=one(result,a["own-inverse/after/"+n+".hepta"],a["own-inverse/before/"+n+".hepta"],n)
 require(sha(result)==d["parent_sha256"] and len(functions(result))==1317,"complete common1317 recovered")
 return result
def structure(candidate,a=None):
 a=atoms()if a is None else a
 parent=own_inverse(candidate,a);external=external_inverse(candidate,a);common=common_inverse(parent,a)
 require(sha(candidate)==SOURCE,"exact independently named unified candidate")
 return parent,external,common
def recover_parent(candidate):return structure(candidate)[0]
def recover_own(candidate):return recover_parent(candidate)
def recover_external(candidate):return structure(candidate)[1]
def recover_common1317(candidate):return structure(candidate)[2]
def verify_inputs(bind=None):
 contract_raw=stable(HERE/"source-contract.json")
 if bind is not None:require(bind(HERE/"source-contract.json",sha(contract_raw))==contract_raw,"complete contract binding")
 c=json.loads(contract_raw)
 require(c["schema"]=="heptatorch.rankn-unified1396.source-contract.v1","fixed contract schema")
 require(c["source_sha256"]==SOURCE and c["functions"]==1396 and c["own_source_sha256"]==PARENT_SHA and c["external_source_sha256"]==EXTERNAL_SHA,"exact three-source identity")
 require(c["changed_own_functions"]==CHANGED and c["added_functions"]==ADDED,"exact full body sets")
 require(c["native_executed"]is False and c["qualification_transferred"]is False and c["fresh_full800_executed"]is False,"SOURCE-only scope")
 expected=set(ATOMS)|{"aggregate.hepta","project.py","source_controls.py","source_gate.py","README.md"}
 require(set(c["local_inputs"])==expected,"whole local source domain")
 values={HERE/"source-contract.json":contract_raw}
 for name,pin in c["local_inputs"].items():
  require(not Path(name).is_absolute() and ".."not in Path(name).parts and str(Path(name))==name,"normalized relative source")
  raw=stable(HERE/name,pin)
  if name in ATOMS:require(pin==ATOMS[name],"fixed whole atom identity")
  if bind is not None:require(bind(HERE/name,pin)==raw,"complete outer source binding")
  values[HERE/name]=raw
 require(sha(values[HERE/"aggregate.hepta"])==SOURCE,"complete aggregate identity")
 for path,raw in values.items():require(stable(path,sha(raw))==raw,"all source inputs stable")
 return values
def verify_source(candidate,bind=None):
 inputs=verify_inputs(bind);require(candidate==inputs[HERE/"aggregate.hepta"],"entire supplied source equals installed source")
 a={name:inputs[HERE/name]for name in ATOMS};parent,external,common=structure(candidate,a)
 return {"schema":"heptatorch.rankn-unified1396.source-proof.v1","source_sha256":SOURCE,"functions":1396,"source_contract_sha256":sha(inputs[HERE/"source-contract.json"]),"own_source_sha256":sha(parent),"external_source_sha256":sha(external),"common1317_source_sha256":sha(common),"changed_own_functions":CHANGED,"added_functions":ADDED,"own1346_complete_bodies_unchanged":True,"whole_own_inverse":True,"whole_external_inverse":True,"whole_common1317_inverse":True,"inputs":{str(p.relative_to(HERE)):{"bytes":len(v),"sha256":sha(v)}for p,v in inputs.items()},"native_executed":False,"qualification_transferred":False,"fresh_full800_executed":False}
def compose(parent_path=None):
 a=atoms();parent=a["parents/own1347.hepta"]
 if parent_path is not None:require(stable(parent_path,PARENT_SHA)==parent,"supplied complete own parent")
 candidate=one(parent,a["before/command.hepta"],a["after/command.hepta"],"new dispatcher")
 candidate+=b"".join(a["added/"+n+".hepta"]for n in ADDED)
 structure(candidate,a)
 return candidate,verify_source(candidate)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--parent",type=Path);ap.add_argument("--output",type=Path);ap.add_argument("--candidate",type=Path)
 args=ap.parse_args();raw,proof=compose(args.parent)
 if args.candidate:require(stable(args.candidate,SOURCE)==raw,"whole candidate file")
 if args.output:
  args.output.mkdir(parents=True,exist_ok=False);(args.output/"aggregate.hepta").write_bytes(raw);(args.output/"source-proof.json").write_bytes((json.dumps(proof,sort_keys=True,indent=2)+"\n").encode())
 print(json.dumps({k:v for k,v in proof.items()if k!="inputs"},sort_keys=True))
if __name__=="__main__":main()
'''
config={"source_sha256":sha(candidate),"own_source_sha256":OWN_SHA,"external_source_sha256":EXT_SHA,"added":names,"atoms":local.copy()}
project=project_template.replace("__CONFIG__",repr(config)).encode()
put(Q/"project.py",project)
controls=r'''#!/usr/bin/env python3
"""Whole-source corruption controls; no native execution."""
import importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load():
 spec=importlib.util.spec_from_file_location("_unified1396",HERE/"project.py");p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);return p
def run(p=None):
 p=load()if p is None else p
 raw,proof=p.compose();a=p.atoms();rows=[]
 old_empty=a["external-inverse/rankn_i64_empty_layout_v1/before/rankn_i64_default_permuted_strides.hepta"]
 variants=[
 ("whole_own_parent_instead",a["parents/own1347.hepta"]),
 ("external_symbol_variant_without_own_core",p.recover_external(raw)),
 ("missing_last_helper",raw[:-len(a["added/"+p.ADDED[-1]+".hepta"])]),
 ("duplicated_last_helper",raw+a["added/"+p.ADDED[-1]+".hepta"]),
 ("previous_public_dispatcher",raw.replace(a["after/command.hepta"],a["before/command.hepta"],1)),
 ("pre1110_empty_output_body",raw.replace(a["added/rankn_i64_default_permuted_strides.hepta"],old_empty,1)),
 ("external_copy_body_only",raw.replace(a["bridge/own-copy.hepta"],a["bridge/external-copy.hepta"],1)),
 ("external_helper_body_only",raw.replace(a["bridge/own-helper.hepta"],a["bridge/external-helper.hepta"],1)),
 ("original_unresolved_added_callee",raw.replace(a["bridge/own-compatible-layout.hepta"],a["bridge/external-layout.hepta"],1)),
 ("lost_original_constructor",raw.replace(a["own-inverse/added/rankn_wire_geometry_count.hepta"],b"",1)),
 ("old_unprotected_public_node",raw.replace(a["own-inverse/after/public_node.hepta"],a["own-inverse/before/public_node.hepta"],1)),
 ("old_slot_audit",raw.replace(a["own-inverse/after/so_audit_records.hepta"],a["own-inverse/before/so_audit_records.hepta"],1)),
 ("tail_order_swapped",raw[:-len(a["added/"+p.ADDED[-2]+".hepta"]+a["added/"+p.ADDED[-1]+".hepta"])]+a["added/"+p.ADDED[-1]+".hepta"]+a["added/"+p.ADDED[-2]+".hepta"])
 ]
 assert len({p.sha(x)for _,x in variants})==len(variants) and all(x!=raw for _,x in variants)
 for label,bad in variants:
  errs=[]
  for gate in (p.structure,p.verify_source):
   try:gate(bad)
   except (ValueError,KeyError)as e:errs.append(type(e).__name__+": "+str(e))
   else:raise ValueError("source corruption accepted: "+label)
  rows.append({"name":label,"bytes":len(bad),"sha256":p.sha(bad),"refusals":errs})
 assert p.compose()[0]==raw
 return {"schema":"heptatorch.rankn-unified1396.source-controls.v1","status":"PASS_SOURCE_CONTROLS_ONLY","source_sha256":p.SOURCE,"distinct_complete_sources":len(rows),"refusals":2*len(rows),"rows":rows,"native_executed":False,"numerical_qualification":False}
if __name__=="__main__":print(json.dumps(run(),sort_keys=True))
'''.encode()
put(Q/"source_controls.py",controls)
gate=r'''#!/usr/bin/env python3
"""Full original HIA parser/ABI/global SSA and original partition; SOURCE only."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,subprocess,sys
HERE=Path(__file__).resolve().parent
def load(name):
 spec=importlib.util.spec_from_file_location("_unified1396_"+name,HERE/(name+".py"));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def write(path,value):
 path.write_bytes((json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
 p=load("project");b=load("build_portable");a=load("alpha");control=load("source_controls")
 raw,proof=p.compose();parsed=b.parse_source(raw);b.require(parsed["functions"]==1396,"full candidate population")
 signatures=a.signature_table(parsed["definitions"])
 support={}
 for name in ("rng03","owners"):
  data=p.stable(HERE/(name+".hepta"),b.SUPPORT[name]);unit=b.parse_source(data,unit=True)
  support[name]={"bytes":len(data),"sha256":b.sha(data)}
  for n,sig in unit["signatures"].items():
   v=(tuple(x.decode()for x in sig[0]),tuple(x.decode()for x in sig[1]))
   b.require(n not in signatures or signatures[n]==v,"exact support call ABI "+n);signatures[n]=v
 rows=[a.audit(body,signatures,True)for body in parsed["definitions"].values()]
 write(out/"whole-function-ssa-abi.json",{"functions":len(rows),"blocks":sum(x["blocks"]for x in rows),"rows":rows,"support":support,"original_parser_sha256":b.sha(p.stable(HERE/"alpha.py"))})
 controls=control.run(p);write(out/"source-controls.json",controls)
 write(out/"source-proof.json",proof)
 cmd=[sys.executable,"-I","-S","-B",str(HERE/"partition_portable.py"),"--runtime",str(HERE/"aggregate.hepta"),"--rng",str(HERE/"rng03.hepta"),"--owners",str(HERE/"owners.hepta"),"--name","rankn-unified1396-source-v1","--prefix","rankn_unified1396","--output",str(out/"partition")]
 proc=subprocess.run(cmd,cwd=out,env={},capture_output=True,timeout=180)
 (out/"partition.stdout").write_bytes(proc.stdout);(out/"partition.stderr").write_bytes(proc.stderr)
 b.require(proc.returncode==0 and not proc.stderr,"original partition refused")
 partition=json.loads((out/"partition/partition.json").read_bytes())
 b.require(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN"and partition["functions"]==1396 and partition["source_sha256"]==p.SOURCE,"complete original partition")
 inputs=p.verify_inputs()
 report={"schema":"heptatorch.rankn-unified1396.source-gate.v1","status":"PASS_COMPLETE_SOURCE_INVERSES_SSA_ABI_AND_PARTITION_ONLY","source_sha256":p.SOURCE,"functions":1396,"blocks":parsed["blocks"],"instructions":parsed["instructions"],"whole_own_inverse":True,"whole_external_inverse":True,"whole_common1317_inverse":True,"all1346_own_core_bodies_unchanged":True,"complete_source_inputs":len(inputs),"source_contract_sha256":b.sha(p.stable(HERE/"source-contract.json")),"project_sha256":b.sha(p.stable(HERE/"project.py")),"global_ssa_abi_functions":len(rows),"source_variants":controls["distinct_complete_sources"],"source_refusals":controls["refusals"],"units_planned":partition["units_planned"],"compiler_executed":False,"native_executed":False,"torch_executed":False,"fresh_full800_executed":False,"qualification_transferred":False,"partition_argv":cmd}
 write(out/"report.json",report)
 print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
'''.encode()
put(Q/"source_gate.py",gate)
readme="""# Unified Rank-N core and I64 operators — source only

This independent candidate preserves all 1,346 non-command bodies of the complete
own 1,347-function runtime. It replaces only the outer command body and appends
49 final bodies from commit 1110ffa8ef60523d25792768381390ec83fb693f.
Of those, 48 bodies remain byte-identical; rankn_i64_default_layout has exactly
one callee name normalized to the preserved own helper. Both complete bodies
and the failed v1 source identity remain in the exact inverse proof.
The complete original dispatcher remains the first previous-command alias.

The external 1,396-function source is recovered byte for byte by a two-body
copy-helper symbol/binding bridge and that single caller-name restoration.
Its five composition layers are also fully
reversed, including the latest empty-result stride correction. The independent
own inverse removes the exact ordered suffix and restores the old command,
then recovers all bytes of the common 1,317-function source.

## Interface boundary

147 remains the original rank 0–64, six-dtype, no-AD constructor/query/read/C-copy/
release/detached-alias interface. Its zero-aware constructor is unchanged:
a trailing zero dimension can make a shape admissible even where PyTorch rejects
an earlier overflowing constructor prefix. This known domain difference remains.
The internal geometry hold, reverse audit, release and legacy lookup guards
are unchanged.

148 adds all-element I64 sum/product/amin/amax; 149 adds explicitly C-layout I64
broadcast add/sub/mul; 150 adds default-layout versions; 151 adds single-axis I64
reductions. These complete source bodies include the 1110 empty-output stride
repair. No previous numerical or native result transfers to this new candidate.
Opcode 152 has no top-level dispatcher in this source. A matching constant in
the inspect encoder is an output-field offset; its complete body is retained.

## Portable source APIs

project.py exposes compose(parent_path=None), verify_inputs(),
verify_source(candidate, bind=None), recover_parent(candidate),
recover_own(candidate), recover_external(candidate), recover_common1317(candidate).
All execution inputs are relative to this directory, including the complete
own parent. Provenance paths in origins are documentary and never dereferenced.
The supplied parent option must be byte-identical to that local pinned parent.

Run project.py with --output pointing to a new directory, or run
source_gate.py --output NEW_DIRECTORY for original full-function parser/ABI/SSA,
13 complete-source mutations, and the unchanged original source partition.
The source gate does not invoke a compiler, executable or Torch. The original
build_portable.py and partition_portable.py are included unchanged for a later
separately authorized build. Full PyTorch compatibility and new-image numerical
qualification remain unestablished.
"""
put(Q/"README.md",readme.encode())
put(Q/"aggregate.hepta",candidate)
contract={"schema":"heptatorch.rankn-unified1396.source-contract.v1","source_sha256":sha(candidate),"functions":1396,"own_source_sha256":OWN_SHA,"external_source_sha256":EXT_SHA,"external_git_commit":TARGET,"common1317_source_sha256":COMMON,"changed_own_functions":["command"],"unchanged_own_functions":1346,"added_functions":names,"native_executed":False,"qualification_transferred":False,"fresh_full800_executed":False,"local_inputs":dict(local,**{"aggregate.hepta":sha(candidate),"project.py":sha(project),"source_controls.py":sha(controls),"source_gate.py":sha(gate),"README.md":sha(readme.encode())})}
put(Q/"source-contract.json",jbytes(contract))
# Draft source is a complete independent copy for root integration; no generated cache files.
for path in sorted(Q.rglob("*")):
 if path.is_file():
  rel=path.relative_to(Q);put(S/rel,path.read_bytes())
spec=types.ModuleType("_unified1396_generator_selfcheck");spec.__file__=str(Q/"project.py");exec(compile(project,str(Q/"project.py"),"exec",dont_inherit=True),spec.__dict__)
rebuilt,proof=spec.compose();need(rebuilt==candidate,"actual portable construction exact")
need(spec.recover_parent(candidate)==own and spec.recover_external(candidate)==ext,"independent whole source inverses")
need(spec.recover_common1317(candidate)==stable(SN/"integrated_is_set_to1317_v1/aggregate.hepta",COMMON),"whole common bytes")
for path,meta in list(INPUTS.items()):stable(Path(path),meta["sha256"])
manifest=[]
for path in sorted(Q.rglob("*")):
 if path.is_file():
  raw=path.read_bytes();manifest.append({"path":str(path.relative_to(Q)),"bytes":len(raw),"sha256":sha(raw),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"mode":"100644"})
put(D/"production-manifest.json",jbytes({"root":str(Q),"files":manifest}))
put(D/"source-input-inventory.json",jbytes(INPUTS))
put(D/"opcode152-census.json",jbytes(opcode_context))
report={"schema":"heptatorch.rankn-unified1396.installation.v1","status":"PASS_COMPLETE_PORTABLE_COMPOSITION_AND_TWO_SOURCE_INVERSES_ONLY","source_sha256":sha(candidate),"source_bytes":len(candidate),"functions":1396,"project":pin(Q/"project.py"),"contract":pin(Q/"source-contract.json"),"aggregate":pin(S/"aggregate.hepta"),"production_root":str(Q),"draft_root":str(S),"whole_own_inverse":True,"whole_external_inverse":True,"whole_common1317_inverse":True,"changed_own_functions":["command"],"own_bodies_unchanged":1346,"external48_added_bodies_unchanged":True,"normalized_added_function":"rankn_i64_default_layout","preserved_failed_v1_source_sha256":sha(initial_candidate),"added_functions":names,"source_input_count":len(INPUTS),"production_files":len(manifest),"opcode152_literal_context":constant_context,"compiler_executed":False,"native_executed":False,"fresh_full800_executed":False,"qualification_transferred":False}
put(D/"installation-report.json",jbytes(report))
print(json.dumps(report,sort_keys=True))
