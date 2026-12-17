import hashlib,importlib,json,pathlib,sys
data=json.loads(sys.argv[1]);base=pathlib.Path("/tmp/HeptaTorch-saved3146-independent-review-v1");base.mkdir(exist_ok=False)
def pin(raw):
 if isinstance(raw,str):raw=raw.encode()
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
for n,s in data["current"].items():(base/n).write_text(s)
d=json.loads(data["current"]["derivations.json"])
root=pathlib.Path("/tmp/HeptaTorch-current-clone3143-gate-source-v1/repository")
sys.path.insert(0,str(root/"tests/current_f64_clone3143_v1"))
import binding,paired_readback
def verify(label,text,proof):
 assert pin(text)==proof["original"],(label,"original")
 value=text
 for e in proof["edits"]:
  assert value.count(e["before"])==e["count"] and e["after"] not in value,(label,"forward")
  value=value.replace(e["before"],e["after"])
 assert pin(value)==proof["effective"],(label,"effective")
 reverse=value
 for e in reversed(proof["edits"]):
  assert reverse.count(e["after"])==e["count"],(label,"reverse")
  reverse=reverse.replace(e["after"],e["before"])
 assert reverse==text,(label,"whole inverse")
 compile(value,label,"exec")
 return dict(label=label,original=pin(text),effective=pin(value),edits=len(proof["edits"]),whole_inverse=True,compiled=True)
checks=[
 verify("whole3143 binding to3146",binding._effective,d["binding"]["current"]),
 verify("whole3143 paired reader to3146",paired_readback.source,d["paired_readback"]["current"]),
 verify("whole original105 binding",data["prior"]["tests/f64_inplace_ad_saved_v1/binding.py"],d["original105_binding"]),
 verify("whole v3 binding factory",data["prior"]["tests/f64_inplace_ad_saved_v3/adapter.py"],d["v3_binding_factory"]),
 verify("whole v5 pipeline",data["prior"]["tests/f64_inplace_ad_saved_v5/adapter.py"],d["v5_pipeline"])
]
for n,s in data["current"].items():
 if n.endswith(".py"):compile(s,n,"exec")
result=dict(schema="heptatorch.current3146.saved105.independent-source-review.v1",status="PASS_WHOLE_SOURCE_INVERSES_AND_STATIC_WIRING_ONLY",fixed_ref="8ae0697a936d2d9ec05dfcfdcd25b721b24f70b8",files={n:pin(s) for n,s in data["current"].items()},checks=checks,
 findings=["Seven source inputs are passed through the whole original composer and actual physical arguments.","All four complete paired-builder inverse layers remain:2806/3125/3131/3143/3146.","Actual candidate profile and both native trees are still read; prior numerical15-cold qualification is not transferred.","Original105 v5 population, v4 live-generation observer, complete Model and reference are not modified by the supplied adapter.","The base105 dynamic binding loader registers the module before executing the shared current reader; absolute capture strings are preserved.","candidate-kind f64 is only the old pipeline discriminator and does not add dtype qualification."],
 original_resources_or_expected_values_changed=False,actual_fullbind_executed=False,native_executed=False,Torch_executed=False,limitations="Four proposed sources and five whole transformations reviewed; no new physical source restoration, actual3146 full admission or numerical execution.")
raw=json.dumps(result,indent=2,sort_keys=True)+"\n";(base/"report.json").write_text(raw);print(json.dumps({"report":raw,"sha256":pin(raw)["sha256"],"bytes":len(raw)}))
