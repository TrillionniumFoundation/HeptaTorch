"""Frozen literal F64 empty-gradient SGD inputs; expected observations come only from Torch."""
import hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIXTURE_BYTES=23785
FIXTURE_SHA256="e7c627bd46671294a9b30ce80501bb0261b500e11097a10ac4ee6aff534be850"
POPULATION_SHA256="e6aa270007a68cfc550f3a2d3f85f09dc72c979f3e89ef28d08e5d6ac92242e1"
CASES=48
EVENTS=144
def need(value,message):
 if not value:raise ValueError(message)
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def cases():
 raw=(HERE/"cases.json").read_bytes()
 need(len(raw)==FIXTURE_BYTES and hashlib.sha256(raw).hexdigest()==FIXTURE_SHA256,"whole literal input population")
 rows=json.loads(raw)
 need(len(rows)==CASES and digest(rows)==POPULATION_SHA256,"all48 exact cases")
 need([r["id"] for r in rows]==list(range(CASES)) and len({r["name"] for r in rows})==CASES,"unique complete fixed population")
 need(sum(len(r["actions"]) for r in rows)==EVENTS and sum(r["requires_grad"] for r in rows)==8,"144 steps and8 prior admitted controls")
 for r in rows:
  need(type(r["requires_grad"]) is bool and r["actions"]==["step0","step1","step2"] and r["error_events"]==0,"literal no-gradient step sequence")
  need(r["lr_word"] in (0,2147483648,1040187392,1065353216),"literal signed-zero or finite learning rate")
  t=r["recipe"];shape,strides=t["shape"],t["strides"];count=math.prod(shape);raw=bytes.fromhex(t["physical_hex"])
  need(t["dtype"]==4 and len(shape)==len(strides)<=4 and 0<=count<=256 and all(type(x) is int and x>=0 for x in shape+strides) and type(t["offset"]) is int and t["offset"]>=0 and len(raw)>0 and len(raw)%8==0,"complete bounded source geometry")
  last=t["offset"]+sum((n-1)*s for n,s in zip(shape,strides)) if count else t["offset"]
  need(last<len(raw)//8 if count else last<=len(raw)//8,"entire address domain")
 return rows
