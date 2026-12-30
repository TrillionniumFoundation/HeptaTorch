import base64,copy,hashlib,json,pathlib,zlib,ast
P=pathlib.Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def side(v):
 b=v["whole_utf8"].encode();assert pin(b)=={k:v[k] for k in ("bytes","sha256")};return b
source=(P/"SOURCE.py").read_bytes();packet=(P/"PACKET.json").read_bytes();launch=(P/"LAUNCH.json").read_bytes();q=json.loads(launch)
assert pin(source)==dict(bytes=39823,sha256="5e4e68f8c2f1d6f882a73ba001749259a90799a84a09341703e8fa0ace48208f")
assert pin(packet)==dict(bytes=446947,sha256="8f1deebd46d12a3c57a21fb7f081f4c8bc824c58be4a520aeb76477d95b5c84b")
assert q["args"]==["-I","-S","-B","-c",source.decode()] and q["stdin"]==packet.decode()
assert (q["host"],q["executable"],q["cwd"],q["env"],q["nice"],q["timeout_seconds"],q["memory_max_bytes"])==("ai395","/usr/bin/python3","/home/qq/HeptaTorch-work",{"PYTHONHASHSEED":"0"},19,35,268435456)
assert q["idempotency_key"]=="r54-matching-inspection-source110-materialize-v1"
e=json.loads((P/"LAUNCH_INVERSE.zlib.json").read_bytes());c=base64.b64decode(e["data_base64"],validate=True);assert pin(c)==e["compressed"]
z=zlib.decompressobj();raw=z.decompress(c,e["decoded"]["bytes"]+1);assert z.eof and not z.unused_data and not z.unconsumed_tail and z.flush()==b"" and pin(raw)==e["decoded"]
inv=json.loads(raw);before=side(inv["before"]);after=side(inv["after"]);assert after==launch and pin(before)==dict(bytes=378119,sha256="e8cc1357d33ee3ba4077bc17aa19ad08e30689638860f6f31b382d2d3e26b6ec")
assert {tuple(x["path"]) for x in inv["edits"]}=={("args",),("stdin",),("idempotency_key",)}
def replay(v,edits,forward):
 v=copy.deepcopy(v)
 for e in edits:
  old,new=(e["before"],e["after"]) if forward else (e["after"],e["before"])
  node=v
  for k in e["path"][:-1]:node=node[k]
  k=e["path"][-1];assert node[k]==old;node[k]=copy.deepcopy(new)
 return v
assert enc(replay(json.loads(before),inv["edits"],True))==after
assert enc(replay(json.loads(after),list(reversed(inv["edits"])),False))==before
sx=json.loads((P/"SOURCE_INVERSE.json").read_bytes());a=side(sx["before"]);b=side(sx["after"]);assert a==b"" and b==source and len(sx["edits"])==1
ed=sx["edits"][0];assert ed["offset"]==0 and ed["before"]=="" and ed["after"].encode()==source and pin(a)==ed["whole_before"] and pin(b)==ed["whole_after"]
tree=ast.parse(source);constants={}
for n in tree.body:
 if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ("FROZEN","PACKET_PIN","EXPECTED_OUTPUTS"):
  if n.targets[0].id=="PACKET_PIN":
   assert isinstance(n.value,ast.Dict);constants[n.targets[0].id]=ast.literal_eval(n.value)
  else:
   assert isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.value.id=="json" and n.value.func.attr=="loads" and len(n.value.args)==1
   constants[n.targets[0].id]=json.loads(ast.literal_eval(n.value.args[0]))
assert constants["FROZEN"]==json.loads(packet)["request"] and constants["PACKET_PIN"]==pin(packet) and len(constants["EXPECTED_OUTPUTS"])==120
out=dict(status="PASS_EXACT_SOURCE_PACKET_AND_WHOLE_ORIGINAL_LAUNCH_INVERSE",source=pin(source),packet=pin(packet),launch=pin(launch),whole_inverse=pin(raw),unchanged_launch_fields=sorted(set(q)-{"args","stdin","idempotency_key"}),source_additive_whole_inverse=True,expected_payload_files=120,native_execution=False,full_SOURCE_admission=None)
(P/"ROOT_REVIEW.json").write_bytes(enc(out));print(json.dumps(out,sort_keys=True))
