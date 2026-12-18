"""Immutable literal F64 binary-AD reference population; no numeric expected values."""
import hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIXTURE_BYTES=169080
FIXTURE_SHA256="b5a924393ba863d07de20c90ba493384e9456212e4eb66e1235d0c17473f73ee"
POPULATION_SHA256="93799b28d56ae5c667c1ca1d123ac019bae9db4762834b82759122c14c20fdc5"
CASES=168
EVENTS=480
BACKWARDS=444
ERRORS=15
def need(ok,message):
 if not ok:raise ValueError(message)
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def broadcast_domain(left,right):
 if len(left)>4 or len(right)>4 or left==right:return False
 if not all(type(n) is int and n>0 for n in left+right):return False
 rank=max(len(left),len(right));a=[1]*(rank-len(left))+left;b=[1]*(rank-len(right))+right
 if not all(x==y or x==1 or y==1 for x,y in zip(a,b)):return False
 output=[max(x,y) for x,y in zip(a,b)]
 return 1<=math.prod(left)<=256 and 1<=math.prod(right)<=256 and 1<=math.prod(output)<=256
def cases():
 raw=(HERE/"cases.json").read_bytes();need(len(raw)==FIXTURE_BYTES and hashlib.sha256(raw).hexdigest()==FIXTURE_SHA256,"whole literal derived168 bounded broadcast population")
 rows=json.loads(raw);need(len(rows)==CASES and digest(rows)==POPULATION_SHA256,"entire fixed population identity")
 need([r["id"] for r in rows]==list(range(CASES)) and len({r["name"] for r in rows})==CASES,"all unique fixed cases")
 need(sum(len(r["actions"]) for r in rows)==EVENTS and sum(r["error_events"] for r in rows)==ERRORS and sum(sum(a.startswith("backward_") for a in r["actions"]) for r in rows)==BACKWARDS,"all declared event and error populations")
 for r in rows:
  need(r["operation"] in ("add","sub","mul","div") and r["operation_selector"]=={"add":1,"sub":2,"mul":3,"div":4}[r["operation"]],"one literal binary operation")
  need(len(r["tensors"])==len(r["requires_grad"])==2 and all(type(q) is bool for q in r["requires_grad"]) and any(r["requires_grad"]),"two explicit gradient flags")
  for t in r["tensors"]:
   shape,strides=t["shape"],t["strides"];count=math.prod(shape);raw=bytes.fromhex(t["physical_hex"])
   need(t["dtype"]==4 and len(shape)==len(strides)<=4 and 0<=count<=256 and all(type(x) is int and x>=0 for x in shape+strides) and t["offset"]>=0 and len(raw)%8==0,"entire bounded F64 input geometry")
   maximum=t["offset"]+sum((n-1)*s for n,s in zip(shape,strides)) if count else t["offset"]
   need((maximum<len(raw)//8) if count else t["offset"]<=len(raw)//8,"all logical addresses within fixed physical input")
  if r["scope"]=="both_grad_same_shape":need(r["requires_grad"]==[True,True] and r["tensors"][0]["shape"]==r["tensors"][1]["shape"],"explicit first implementation domain")
  need(r["scope"]=="positive_rank4_broadcast_distinct_leaf" and r["requires_grad"] in ([True,False],[False,True],[True,True]) and not r["shared_parent"] and broadcast_domain(r["tensors"][0]["shape"],r["tensors"][1]["shape"]),"explicit positive bounded four-operation broadcast distinct-leaf domain")
  if r["shared_parent"]:need(r["tensors"][0]==r["tensors"][1] and r["requires_grad"]==[True,True],"one actual repeated leaf")
 return rows
