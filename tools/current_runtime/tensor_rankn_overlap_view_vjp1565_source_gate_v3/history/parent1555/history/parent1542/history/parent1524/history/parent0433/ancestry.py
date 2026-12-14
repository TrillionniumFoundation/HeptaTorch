#!/usr/bin/env python3
"""Byte-exact ancestral source reconstruction; never evaluates HIA or a prior project."""
import hashlib,json,re
PATTERN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
PAYLOAD={"bytes":5477797,"sha256":"e99f700bae445b9e1f835239ddf30d6ebfd03c1ea720475cb2c69aafb7b11c6c","git_blob_sha1":"0e67a71563619b4f7f25ede60138374b72212f28"}
STAGES=(
 (1467,4786676,"3295b4f7796b5a537b5fbecf8f8f30988959c8b6cba42fab8c4b7f401f8a836b"),
 (1475,4826361,"a79cd671067a8dfcb6f8b5623e7a9c44eb58cd11ef03bd50e40d259cd7a27b1a"),
 (1486,4868484,"d61679e8d0868bcc8395011ceef5cf0fbf2dbfef15a199aafe669a26e3cd771a"),
 (1487,4873464,"9ca6da259f4a0c11a9016f47700d56a0947ea22bc57abd1a2f2eae5dfc761bf1"),
 (1493,4886611,"69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c"),
)
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def functions(raw):
 rows=[(m.group(1).decode("ascii"),m.group(0))for m in PATTERN.finditer(raw)]
 need(len(rows)==len({name for name,body in rows}),"unique complete function names")
 return rows
def checked(raw,row,label):
 need(type(raw)is bytes and len(raw)==row["bytes"]and sha(raw)==row["sha256"],"whole fixed "+label)
 if "git_blob_sha1"in row:need(git(raw)==row["git_blob_sha1"],"whole Git identity "+label)
 return raw
def stage(raw,number):
 count,size,digest=STAGES[number]
 need(len(raw)==size and sha(raw)==digest and len(functions(raw))==count,"complete ancestry stage "+str(count))
 return dict(functions=count,bytes=size,sha256=digest,git_blob_sha1=git(raw))
def inverse(current,changes,added,label):
 tail=b"".join(added)
 need(bool(tail)and current.endswith(tail),"exact complete appended tail "+label)
 restored=current[:-len(tail)]
 for before,after in reversed(changes):
  need(before!=after and restored.count(after)==1 and restored.count(before)==0,"unique whole reverse body "+label)
  restored=restored.replace(after,before,1)
 forward=restored
 for before,after in changes:
  need(forward.count(before)==1 and forward.count(after)==0,"unique whole forward body "+label)
  forward=forward.replace(before,after,1)
 need(forward+tail==current,"whole forward/inverse "+label)
 old=functions(restored);new=functions(current)
 need([name for name,body in new[:len(old)]]==[name for name,body in old],"complete parent order "+label)
 changed={before.split(b"(",1)[0][3:].decode()for before,after in changes}
 need(all(oldbody==newbody for (name,oldbody),(newname,newbody)in zip(old,new)if name not in changed),"all undeclared complete bodies "+label)
 need([body for name,body in new[len(old):]]==added,"complete added bodies and order "+label)
 return restored
def verify_parent_chain(parent,payload_raw):
 checked(payload_raw,PAYLOAD,"original complete224 source payload")
 payload=json.loads(payload_raw);need(len(payload["files"])==224,"original224 source files")
 table={}
 for row in payload["files"]:
  name=row["name"];need(type(name)is str and name not in table and not name.startswith("/")and".."not in name.split("/"),"unique relative original payload name")
  raw=row["text"].encode("utf-8");checked(raw,row,name)
  need(row["mode"]in(0o600,0o644),"original source mode")
  table[name]=raw
 need(payload["expected_functions"]==1493 and payload["expected_source_sha256"]==STAGES[-1][2],"original1493 payload claim")
 def item(name):
  need(name in table,"complete original source "+name);return table[name]
 stage(parent,4)
 project=item("project.py")
 marker=b"CONFIG=json.loads(r'''";need(project.count(marker)==1,"one original fill configuration")
 config_raw=project.split(marker,1)[1].split(b"''')",1)[0]
 config=json.loads(config_raw)
 need(config["changed"]==["command"]and len(config["added"])==6,"complete original fill change domain")
 changes=[(item("before/"+name+".hepta"),item("after/"+name+".hepta"))for name in config["changed"]]
 added=[item("added/"+name+".hepta")for name in config["added"]]
 p1487=inverse(parent,changes,added,"1493 to1487");stage(p1487,3)
 prefix="history/parent1487/history/inactive1487/"
 promotion=prefix+"tools/current_runtime/tensor_where_promotion1487_v1/"
 config=json.loads(item(promotion+"composition.json"))
 need(config["changed"]==["rankn_where_tensor","rankn_where_fill"]and config["added"]==["rankn_where_promoted_dtype"],"complete original promotion change domain")
 changes=[(item(promotion+"before/"+name+".hepta"),item(promotion+"after/"+name+".hepta"))for name in config["changed"]]
 added=[item(promotion+"added/"+name+".hepta")for name in config["added"]]
 p1486=inverse(p1487,changes,added,"1487 to1486");stage(p1486,2)
 where=prefix+"origins/where1486/"
 config=json.loads(item(where+"whole-source-inverse.json"))
 need(config["changed_parent_functions"]==["command"]and len(config["added_functions"])==11,"complete original where change domain")
 changes=[(item(where+"before/command.hepta"),item(where+"after/command.hepta"))]
 added=[item(where+"added/"+name+".hepta")for name in config["added_functions"]]
 p1475=inverse(p1486,changes,added,"1486 to1475");stage(p1475,1)
 config=json.loads(item(where+"parent-reconstruction.json"))
 need(len(config["append_order"])==8 and set(config["append_order"])==set(config["added_bodies"]),"complete original masked-scatter change domain")
 changes=[(config["before"].encode(),config["after"].encode())]
 added=[config["added_bodies"][name].encode()for name in config["append_order"]]
 p1467=inverse(p1475,changes,added,"1475 to1467");stage(p1467,0)
 return dict(schema="heptatorch.data-alias1493.complete-ancestry.v1",payload=PAYLOAD,complete_payload_files=224,stages=[stage(raw,i)for i,raw in enumerate((p1467,p1475,p1486,p1487,parent))],whole_inverse_layers=4,whole_forward_layers=4,complete_1467_actual_git="9aebe7dbc5b43ce02e5d217c9c279668b977949a",prior_numerical_qualification_transferred=False)
