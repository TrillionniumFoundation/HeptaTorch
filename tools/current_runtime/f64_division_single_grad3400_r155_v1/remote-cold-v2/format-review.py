import ast,hashlib,json,pathlib,textwrap
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(ok,message):
 if not ok:raise ValueError(message)
p=pathlib.Path("/dev/shm/heptatorch-ng6-singlediv3400-r155-v1/h-v2-packet.json");raw=p.read_bytes();assert pin(raw)=={"bytes":1384071,"sha256":"740127a49e6764b8aa693d9c31fbb0f2f027676a27642fa64327405e64f45819"}
D=json.loads(raw);R=pathlib.Path(D["root"]);source=D["files"]["controller.py"]["text"];ast.parse(source)
for name,row in D["files"].items():assert pin(row["text"].encode())==row["pin"]
inverse=json.loads(D["files"]["controller-inverse.json"]["text"]);restored=source
for e in reversed(inverse["edits"]):
 assert restored.count(e["after"])==e["count"]
 restored=restored.replace(e["after"],e["before"])
assert restored==D["files"]["original-div3399-controller.py"]["text"]
prior=json.loads(D["files"]["basis-div3399-controller-inverse.json"]["text"])
for e in reversed(prior["edits"]):
 assert restored.count(e["after"])==e["count"]
 restored=restored.replace(e["after"],e["before"])
assert restored==D["files"]["original-sub3398-controller.py"]["text"]
lines=source.splitlines();start=next(i for i,l in enumerate(lines) if l.startswith("  old_cold_raw="));end=next(i for i,l in enumerate(lines) if "whole original native configuration inverse" in l)+1
block=textwrap.dedent("\n".join(lines[start:end]))
def read(path):return D["files"][str(path.relative_to(R))]["text"].encode()
scope=dict(read=read,R=R,D=D,json=json,pin=pin,need=need,proof_raw=b"exact source proof placeholder only for config serialization")
exec(compile(block,"complete-original-cold-config-relocation","exec"),scope)
original=read(R/"cold/original-local-config.json")
assert (json.dumps(scope["inverse"],indent=2)+"\n").encode()==original
assert (json.dumps(scope["inverse"],sort_keys=True,indent=2)+"\n").encode()!=original
assert scope["cold"]["frozen_files"]==scope["old_cold"]["frozen_files"] and scope["cold"]["tool_pins"]==scope["old_cold"]["tool_pins"] and scope["cold"]["builder_pins"]==scope["old_cold"]["builder_pins"]
report=dict(status="PASS_WHOLE_CONTROLLER_CHAIN_AND_EXACT_INSERTION_ORDER_CONFIG_INVERSE",code=pin(source.encode()),packet=pin(raw),original_config=pin(original),all_original_byte_equal_assertions_preserved=True,complete_sub3398_div3399_controller_inverse=True,original_sorted_serialization_negative_control_rejected=True,all_frozen_builder_tool_inputs_unchanged=True,Torch_executed=False,native_or_compiler_executed=False,changed_configuration_keys=[r["key"] for r in scope["edits"]])
b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
out=p.with_name("h-v2-format-guard-review.json")
with out.open("xb") as f:f.write(b)
print(json.dumps(dict(status=report["status"],report=pin(b))))
