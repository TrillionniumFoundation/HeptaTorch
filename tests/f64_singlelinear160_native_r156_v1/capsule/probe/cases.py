"""Immutable literal F64 binary-AD reference population; no numeric expected values."""
import hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIXTURE_BYTES=146061
FIXTURE_SHA256="e7591e748509ded3ace32b16d9a52cdeaa721ddbe777a97a24fda553fa5716dd"
POPULATION_SHA256="76d9fd74761cd5cae5595387554114089c263a85c88368bd1eb386fbe1502d7a"
CASES=160
EVENTS=480
BACKWARDS=408
ERRORS=0
def need(ok,message):
 if not ok:raise ValueError(message)
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def cases():
 raw=(HERE/"cases.json").read_bytes();need(len(raw)==FIXTURE_BYTES and hashlib.sha256(raw).hexdigest()==FIXTURE_SHA256,"whole literal derived160 single-gradient add/sub population")
 rows=json.loads(raw);need(len(rows)==CASES and digest(rows)==POPULATION_SHA256,"entire fixed population identity")
 need([r["id"] for r in rows]==list(range(CASES)) and len({r["name"] for r in rows})==CASES,"all unique fixed cases")
 need(sum(len(r["actions"]) for r in rows)==EVENTS and sum(r["error_events"] for r in rows)==ERRORS and sum(sum(a.startswith("backward_") for a in r["actions"]) for r in rows)==BACKWARDS,"all declared event and error populations")
 for r in rows:
  need(r["operation"] in ("add","sub") and r["operation_selector"]=={"add":1,"sub":2}[r["operation"]],"one literal binary operation")
  need(len(r["tensors"])==len(r["requires_grad"])==2 and all(type(q) is bool for q in r["requires_grad"]) and any(r["requires_grad"]),"two explicit gradient flags")
  for t in r["tensors"]:
   shape,strides=t["shape"],t["strides"];count=math.prod(shape);raw=bytes.fromhex(t["physical_hex"])
   need(t["dtype"]==4 and len(shape)==len(strides)<=4 and 0<=count<=256 and all(type(x) is int and x>=0 for x in shape+strides) and t["offset"]>=0 and len(raw)%8==0,"entire bounded F64 input geometry")
   maximum=t["offset"]+sum((n-1)*s for n,s in zip(shape,strides)) if count else t["offset"]
   need((maximum<len(raw)//8) if count else t["offset"]<=len(raw)//8,"all logical addresses within fixed physical input")
  if r["scope"]=="both_grad_same_shape":need(r["requires_grad"]==[True,True] and r["tensors"][0]["shape"]==r["tensors"][1]["shape"],"explicit first implementation domain")
  need(r["scope"]=="single_grad_same_shape" and r["requires_grad"] in ([True,False],[False,True]) and not r["shared_parent"] and r["tensors"][0]["shape"]==r["tensors"][1]["shape"],"explicit single-gradient same-shape distinct-leaf domain")
  if r["shared_parent"]:need(r["tensors"][0]==r["tensors"][1] and r["requires_grad"]==[True,True],"one actual repeated leaf")
 return rows
