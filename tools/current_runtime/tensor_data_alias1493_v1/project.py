#!/usr/bin/env python3
"""Compose the published wide .data branch into actual1493. No HIA execution."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
FROZEN=json.loads(r'''{"origin/parent1493.hepta":{"bytes":4886611,"sha256":"69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c","git_blob_sha1":"23c1ebc8c1d4649514ec20d148c461544781c081"},"origin/published-fixed1445.hepta":{"bytes":4707552,"sha256":"73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278","git_blob_sha1":"ccaaf3fc1077c27e5f3efc4a2b3b318a9b998c09"},"origin/parent1493-source-payload.json":{"bytes":5477797,"sha256":"e99f700bae445b9e1f835239ddf30d6ebfd03c1ea720475cb2c69aafb7b11c6c","git_blob_sha1":"0e67a71563619b4f7f25ede60138374b72212f28"},"origin/parent1493-source-report.json":{"bytes":29450,"sha256":"4ebd41014f8c4d4623ba749dccf2902f85832937dfa43d333d63a9931233e1d1","git_blob_sha1":"cd97772d63b9185ed80378b898856166080543d4"},"origin/parent1493-source-contract.json":{"bytes":54275,"sha256":"f26d5d8663794fb842cb905235b62826f4a89766f3ed50fc4316e47ba75e1929","git_blob_sha1":"5bc2d90c8f08ba78b35b4c561489ff2e2b70b04d"},"origin/parent1493-source-authority.json":{"bytes":83900,"sha256":"2df45582c571f9cddd08dfc8db8601841430a223170a2b156a5bbc720a2efa4b","git_blob_sha1":"989569e8d00b886c307c7b1988ca92398edda57b"},"before/data_alias.hepta":{"bytes":981,"sha256":"e5df04cee4583a2d9d5344a83e472123efabfffd9c4d201351da22e26683bd0a","git_blob_sha1":"487f2a903ef7b63172ba6d073674b05cc7fb5bcd"},"after/data_alias.hepta":{"bytes":981,"sha256":"baec9e87e08393d34871d5846faeb7d97776883aabc5db55ed5f03912dbd47ad","git_blob_sha1":"dbc32dafbeaeda3e0f5d02f0580412f49a232753"},"ancestry.py":{"bytes":5933,"sha256":"83fe0fbd5d61dc5828a760acda6334e99476bc0099110df8b459005e91caf17b","git_blob_sha1":"4e4915b674677bbe170d02c0e0f551a3a8911fd0"}}''')
PARENT_SHA="69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c"
SOURCE_SHA="0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9"
SOURCE_BYTES=4886611
PATTERN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def read(path,pin=None):
 path=Path(path)
 for item in(path,*path.parents):need(not item.is_symlink(),"no source path symlink")
 first=path.lstat()
 need(stat.S_ISREG(first.st_mode)and first.st_nlink==1,"regular single-link whole source")
 raw=path.read_bytes();last=path.lstat()
 fields=lambda st:(st.st_dev,st.st_ino,st.st_size,st.st_mode,st.st_mtime_ns,st.st_ctime_ns)
 need(fields(first)==fields(last)and len(raw)==first.st_size,"stable whole source")
 need(pin is None or sha(raw)==pin,"fixed whole source SHA")
 return raw
def functions(raw):
 rows=[(m.group(1).decode("ascii"),m.group(0))for m in PATTERN.finditer(raw)]
 need(len(rows)==len({name for name,body in rows}),"unique complete function names")
 return rows
def _collect(bind=None):
 inputs={}
 for name,row in FROZEN.items():
  path=HERE/name;raw=read(path,row["sha256"])
  need(len(raw)==row["bytes"]and git(raw)==row["git_blob_sha1"],"whole frozen bytes and Git identity "+name)
  if bind is not None:need(bind(path,row["sha256"])==raw,"external full input ledger "+name)
  inputs[path]=raw
 parent=inputs[HERE/"origin/parent1493.hepta"];component=inputs[HERE/"origin/published-fixed1445.hepta"]
 before=inputs[HERE/"before/data_alias.hepta"];after=inputs[HERE/"after/data_alias.hepta"]
 old=dict(functions(parent));published=dict(functions(component))
 need(len(old)==1493 and len(published)==1445 and old["data_alias"]==before and published["data_alias"]==after,"complete actual parent and published component bodies")
 old_line=b"  branch v28 b3(v7) b4(v7,v8)\n";new_line=b"  branch v22 b3(v7) b4(v7,v8)\n"
 need(before.count(old_line)==1 and before.count(new_line)==0 and before.replace(old_line,new_line,1)==after,"only the exact published dtype branch")
 report=json.loads(inputs[HERE/"origin/parent1493-source-report.json"])
 contract=json.loads(inputs[HERE/"origin/parent1493-source-contract.json"])
 need(report["status"]=="PASS_FILL1493_COMPLETE_PARENT_INVERSE_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY"and report["functions"]==1493 and report["source_sha256"]==PARENT_SHA and report["source_bytes"]==SOURCE_BYTES and report["partition_units"]==28,"original actual1493 SOURCE report")
 need(contract["functions"]==1493 and contract["source_sha256"]==PARENT_SHA and contract["source_bytes"]==SOURCE_BYTES and contract["units_planned"]==28 and report["source_contract_sha256"]==sha(inputs[HERE/"origin/parent1493-source-contract.json"]),"original full SOURCE contract identity")
 need(contract["source_payload_sha256"]==sha(inputs[HERE/"origin/parent1493-source-payload.json"]),"original224 payload binding")
 for key in("native_executed","compiler_executed","reference_executed","HIA_interpreted","native_qualification_transferred","full_upstream_contract_qualified"):
  need(report[key]is False and contract[key]is False,"original SOURCE scope "+key)
 module=types.ModuleType("data_alias1493_exact_ancestry");module.__file__=str(HERE/"ancestry.py")
 exec(compile(inputs[HERE/"ancestry.py"],module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
 ancestry=module.verify_parent_chain(parent,inputs[HERE/"origin/parent1493-source-payload.json"])
 return inputs,ancestry
def _verify(candidate,inputs,ancestry):
 parent=inputs[HERE/"origin/parent1493.hepta"];before=inputs[HERE/"before/data_alias.hepta"];after=inputs[HERE/"after/data_alias.hepta"]
 need(type(candidate)is bytes and len(candidate)==SOURCE_BYTES and sha(candidate)==SOURCE_SHA,"whole candidate identity")
 need(parent.count(before)==1 and parent.count(after)==0 and parent.replace(before,after,1)==candidate,"one complete body forward")
 need(candidate.count(after)==1 and candidate.count(before)==0 and candidate.replace(after,before,1)==parent,"whole actual1493 inverse")
 old=functions(parent);new=functions(candidate)
 need(len(old)==len(new)==1493 and [name for name,body in old]==[name for name,body in new],"all1493 complete function order")
 unchanged=0
 for (name,oldbody),(newname,newbody)in zip(old,new):
  if name=="data_alias":need(oldbody==before and newbody==after,"exact single changed body")
  else:need(oldbody==newbody,"whole unchanged parent function "+name);unchanged+=1
 need(unchanged==1492,"all1492 other complete bodies")
 for path,raw in inputs.items():need(read(path,sha(raw))==raw,"all full inputs unchanged")
 return dict(schema="heptatorch.data-alias1493.source-proof.v1",source_sha256=SOURCE_SHA,source_bytes=len(candidate),functions=1493,parent_source_sha256=PARENT_SHA,parent_functions=1493,changed_parent_functions=["data_alias"],added_functions=[],unchanged_parent_functions=1492,complete_parent_inverse=True,complete_function_order_retained=True,complete_published_component_reuse=True,published_component_sha256=FROZEN["origin/published-fixed1445.hepta"]["sha256"],ancestry=ancestry,inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()},compiler_executed=False,native_executed=False,reference_executed=False,HIA_interpreted=False,native_qualification_transferred=False,full_upstream_contract_qualified=False)
def verify_inputs(bind=None):return _collect(bind)[0]
def compose():
 inputs,ancestry=_collect();parent=inputs[HERE/"origin/parent1493.hepta"]
 candidate=parent.replace(inputs[HERE/"before/data_alias.hepta"],inputs[HERE/"after/data_alias.hepta"],1)
 return candidate,_verify(candidate,inputs,ancestry)
def verify_source(candidate,bind=None):
 inputs,ancestry=_collect(bind);return _verify(candidate,inputs,ancestry)
def recover_parent(candidate,bind=None):
 inputs,ancestry=_collect(bind);_verify(candidate,inputs,ancestry)
 return candidate.replace(inputs[HERE/"after/data_alias.hepta"],inputs[HERE/"before/data_alias.hepta"],1)
