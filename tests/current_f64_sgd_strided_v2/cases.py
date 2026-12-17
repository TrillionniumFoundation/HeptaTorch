"""Frozen literal input/event population; no expected numerical outputs are synthesized."""
import hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
COUNTS=json.loads("{\"cases\":56,\"events\":392,\"backward_calls\":168,\"saved_errors\":32,\"sgd_calls\":168,\"zero_none_calls\":56,\"zero_inplace_calls\":0,\"retained_cases\":16,\"nan_input_cases\":8}")
ROWS_JSON_SHA256="053022eaa64cae2781b5008fdc82d910f694b3e1f0784325178e7a03b43e0844"
def digest(sample):
 return hashlib.sha256(json.dumps(sample,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def cases():
 raw=(HERE/"cases.json").read_bytes()
 if hashlib.sha256(raw).hexdigest()!=ROWS_JSON_SHA256:raise ValueError("complete frozen literal population")
 value=json.loads(raw)
 if len(value)!=COUNTS["cases"] or len({x["id"] for x in value})!=len(value):raise ValueError("whole unique population")
 for s in value:
  r=s["recipe"]
  if r["dtype"]!=4 or not 0<=len(r["shape"])<=4 or len(r["strides"])!=len(r["shape"]) or r["numel"]!=math.prod(r["shape"]) or not 0<=r["numel"]<=256:raise ValueError("original bounded F64 rank/count domain")
  if len(bytes.fromhex(r["physical_hex"]))!=8*r["storage_words"] or any(x<0 for x in r["shape"]+r["strides"]):raise ValueError("complete literal storage/layout")
  if r["numel"] and r["offset"]+sum((size-1)*stride for size,stride in zip(r["shape"],r["strides"]))>=r["storage_words"]:raise ValueError("whole physical addressing")
  if s["graph_opcode"]!={"neg":6,"square":51,"mul":3}[s["operation"]] or (s["error_events"] and s["retained"]):raise ValueError("fixed graph and single-path refusal population")
  if any(x not in ("backward0","backward1","backward2","sgd","zero-none","zero-inplace") for x in s["actions"]):raise ValueError("complete literal actions")
 actual=dict(cases=len(value),events=sum(len(s["actions"]) for s in value),backward_calls=sum(a.startswith("backward") for s in value for a in s["actions"]),saved_errors=sum(s["error_events"] for s in value),sgd_calls=sum(a=="sgd" for s in value for a in s["actions"]),zero_none_calls=sum(a=="zero-none" for s in value for a in s["actions"]),zero_inplace_calls=sum(a=="zero-inplace" for s in value for a in s["actions"]),retained_cases=sum(s["retained"] for s in value),nan_input_cases=sum(s["id"].startswith("special-") for s in value))
 if actual!=COUNTS:raise ValueError("whole population count equality")
 return value
