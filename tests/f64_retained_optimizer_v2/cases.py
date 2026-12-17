"""Frozen retained-optimizer inputs only; all numerical outputs come from actual Torch."""
import hashlib,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
COUNTS=json.loads("{\"cases\":96,\"events\":320,\"backward_calls\":160,\"saved_errors\":16,\"optimizer_rejections\":16,\"sgd_calls\":80,\"zero_none_calls\":32,\"zero_inplace_calls\":32,\"retained_cases\":80,\"consumer_cases\":16,\"special_cases\":16,\"forward_calls\":112}")
ROWS_JSON_SHA256="9774fb8a511294fd41052c6f254c595efb6badf9739c3049c3f010092db5cb70"
def digest(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def _recipe(r):
 if r["dtype"]!=4 or not 0<=len(r["shape"])<=4 or len(r["strides"])!=len(r["shape"]) or r["numel"]!=math.prod(r["shape"]) or not 0<=r["numel"]<=256:raise ValueError("original complete F64 rank/count domain")
 if r["offset"]<0 or len(bytes.fromhex(r["physical_hex"]))!=8*r["storage_words"] or any(x<0 for x in r["shape"]+r["strides"]):raise ValueError("complete literal storage/layout")
 if r["numel"] and r["offset"]+sum((size-1)*stride for size,stride in zip(r["shape"],r["strides"]))>=r["storage_words"]:raise ValueError("whole physical addressing")
def cases():
 raw=(HERE/"cases.json").read_bytes()
 if hashlib.sha256(raw).hexdigest()!=ROWS_JSON_SHA256:raise ValueError("whole frozen96 population")
 rows=json.loads(raw)
 if len(rows)!=96 or len({s["id"] for s in rows})!=96:raise ValueError("whole unique96 population")
 for s in rows:
  _recipe(s["recipe"])
  if s["graph_opcode"]!={"neg":6,"square":51}[s["operation"]] or s["constant"] is not None or s["constant_release"] is not None or s["mutation"] is not None:raise ValueError("complete unary target contract")
  if s["consumer"]!=(s["group"]=="consumer-saved-after-step") or s["retained"]!=(s["group"]!="unretained-optimizer-refusal"):raise ValueError("explicit retained/consumer domains")
  if s["error_events"]!=int(s["consumer"] or not s["retained"]):raise ValueError("Saved-preflight or constructor rejection only")
  if any(a not in ("sgd","zero-none","zero-inplace","backward0","backward1","optimizer-reject") for a in s["actions"]):raise ValueError("complete literal event vocabulary")
  if not s["retained"] and s["actions"]!=["optimizer-reject"]:raise ValueError("unretained constructor has no successful optimizer")
  if s["seed_mode"]=="literal-explicit":
   if s["special_matrix"] is None or len(s["seed_recipes"])!=3:raise ValueError("all three literal special seeds")
   for r in s["seed_recipes"]:
    _recipe(r)
    if r["shape"]!=s["recipe"]["shape"]:raise ValueError("same-shape literal special seed")
  elif s["seed_recipes"] is not None or s["seed_mode"] not in ("explicit","implicit"):raise ValueError("original explicit/implicit seed boundary")
  if s["seed_mode"]=="implicit" and s["recipe"]["numel"]!=1:raise ValueError("original one-element implicit seed")
 actual=dict(cases=len(rows),events=sum(len(s["actions"]) for s in rows),backward_calls=sum(a.startswith("backward") for s in rows for a in s["actions"]),saved_errors=sum(s["consumer"] for s in rows),optimizer_rejections=sum(not s["retained"] for s in rows),sgd_calls=sum(a=="sgd" for s in rows for a in s["actions"]),zero_none_calls=sum(a=="zero-none" for s in rows for a in s["actions"]),zero_inplace_calls=sum(a=="zero-inplace" for s in rows for a in s["actions"]),retained_cases=sum(s["retained"] for s in rows),consumer_cases=sum(s["consumer"] for s in rows),special_cases=sum(s["special_matrix"] is not None for s in rows),forward_calls=len(rows)+sum(s["consumer"] for s in rows))
 if actual!=COUNTS:raise ValueError("all96 case/event/control count identities")
 return rows
