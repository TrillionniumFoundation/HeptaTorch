#!/usr/bin/env python3
"""Read complete prepared source/request bytes without executing project source."""
import ast,base64,gzip,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(n):return (HERE/n).read_bytes()
contract=json.loads(read("whole-controller-inverse.json"));code=read("controller.py")
need(pin(code)==contract["effective"],"entire prepared controller")
text=code.decode()
for e in reversed(contract["edits"]):
 need(text.count(e["after"])==e["count"],"complete controller inverse cardinality")
 text=text.replace(e["after"],e["before"])
original=text.encode();need(pin(original)==contract["original"],"whole original613906 controller restored")
for e in contract["edits"]:
 need(text.count(e["before"])==e["count"],"complete controller forward cardinality")
 text=text.replace(e["before"],e["after"])
need(text.encode()==code,"whole original controller forward equality")
tree=ast.parse(code)
literal=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="payload_raw" for t in n.targets))
payload=json.loads(literal);sources=payload["files"]
source_readback=json.loads(read("source-commit-readback.json"))
need(payload["source_commit"]==source_readback["commit"] and payload["complete_consumer_sources_read_back_from_commit"] is True,"real local consumer source commit")
need(payload["source_commit_remote_publication"]=="pending GitHub API recovery","remote publication remains explicit")
for relative,content in sources.items():
 need((ROOT/relative).read_bytes()==content.encode(),"every unchanged complete consumer file "+relative)
 if relative.endswith(".py"):compile(content,relative,"exec",dont_inherit=True,optimize=0)
need(len(sources)==13 and len(payload["basis_files"])==483,"entire source census")
request=json.loads(read("request.json"));transport=json.loads(read("data-transport.json"))
encoded=request["stdin"].encode();need(pin(encoded)==transport["encoded"],"full request stdin")
compressed=base64.b64decode(encoded,validate=True);need(pin(compressed)==transport["gzip"],"full gzip identity")
raw=gzip.decompress(compressed);need(pin(raw)==transport["packet"],"full Python gzip CRC/size/data identity")
packet=json.loads(raw);need(set(packet)=={"files"} and set(packet["files"])==set(transport["files"]),"whole transport member census")
for name,content in packet["files"].items():
 need(content.encode()==read(name) and pin(content.encode())==transport["files"][name],"every exact complete packet member")
 if name.endswith(".py"):compile(content,name,"exec",dont_inherit=True,optimize=0)
need(request["timeout_seconds"]==1200 and request["memory_max_bytes"]==1073741824 and request["cpu_quota_percent"]==100 and request["nice"]==10,"unchanged original source resource profile")
need(request["args"][:4]==["-I","-S","-B","-c"] and request["args"][4]==read("bootstrap.py").decode(),"entire explicit launcher")
compile(code,str(HERE/"controller.py"),"exec",dont_inherit=True,optimize=0)
compile(request["args"][4],str(HERE/"bootstrap.py"),"exec",dont_inherit=True,optimize=0)
result=dict(schema="heptatorch.combined3397.retained96.local-source-request-readback.r148.v1",status="PASS_COMPLETE_SOURCE_REQUEST_DATA_CHECK",consumer_source_local_commit=payload["source_commit"],controller=pin(code),original_controller=pin(original),request=pin(read("request.json")),source_files=len(sources),basis_files=len(payload["basis_files"]),complete_original_controller_inverse=True,complete_Python_gzip_roundtrip=True,all_source_syntax_compiled=True,project_source_executed=False,native_or_Torch_executed=False,remote_publication_pending=True)
print(json.dumps(result,sort_keys=True))
