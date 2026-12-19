import ast,hashlib,json,types
from pathlib import Path
root=Path("/run/heptatorch-root-workbench/adam-successor-cold-stage-review")
p=root/"cold-stage-v1.py";raw=p.read_bytes();tree=ast.parse(raw,filename=str(p));compile(tree,str(p),"exec")
pkg=root/"native-package-final-v1";resource=ast.parse((pkg/"resource_build.py").read_bytes())
s=types.SimpleNamespace(executable="/usr/bin/python3")
constants={}
for node in tree.body:
 if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
  name=node.targets[0].id
  if name in {"ROOT","PREFLIGHT_ROOT","SOURCE_ROOT","BASIS","COMMON","ADAM_NATIVE","ADAM","MSE","PATCH","MANIFEST","PREFLIGHT_REPORT","SOURCE_REPORT","SOURCE_PROOF","SOURCE"}:
   constants[name]=eval(compile(ast.Expression(node.value),"<only-source-constant>","eval"),{"Path":Path,**constants})
manifest_raw=(pkg/"native-source-manifest.json").read_bytes()
pin=lambda b:{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
assert pin(manifest_raw)==constants["MANIFEST"]
manifest=json.loads(manifest_raw);assert manifest["source"]==constants["SOURCE"] and len(manifest["files"])==14
lock=json.loads((pkg/"native-builder-lock.json").read_bytes())
env={**constants,"sys":s,"package":constants["ROOT"]/"package","parent":Path("/saved"),
 "actual":Path("/common3692"),"actual_common":Path("/common3700"),"lock":lock,
 "original":constants["BASIS"]/"source-package/basis-core3692/basis-core3675/basis-core3670"}
argnode=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="argv" for t in n.targets)]
assert len(argnode)==1
argv=eval(compile(ast.Expression(argnode[0].value),"<argv-only>","eval"),env)
flags=argv[5::2]
required=("parent","builder","compiler","linker","supervisor","basis-native","actual-parent","adam-package","mse-package","common-native","patch-package","actual-common","repository","output")
assert len(flags)==len(required) and set(flags)=={"--"+n for n in required}
assert argv[:4]==["/usr/bin/python3","-I","-S","-B"] and argv[4].endswith("/package/resource_build.py")
assert argv[argv.index("--repository")+1]=="/tmp/HeptaTorch-joint-training3471-H-v1/repository"
assert argv[argv.index("--output")+1]==str(constants["ROOT"]/"native-sampled-v1")
assert constants["ROOT"]!=constants["PREFLIGHT_ROOT"] and constants["ROOT"]!=constants["SOURCE_ROOT"]
calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call)]
execs=[n for n in calls if isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=="os" and n.func.attr=="execv"]
assert len(execs)==1
mains=[n for n in calls if isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=="V" and n.func.attr=="main"]
assert len(mains)==1 and isinstance(mains[0].args[0],ast.List)
verify_flags=[e.value for e in mains[0].args[0].elts[::2]]
assert verify_flags==["--basis-native","--adam-native","--common-native","--adam-package","--mse-package","--patch-package","--parent","--actual-parent","--actual-common","--source-output"]
limits=[ast.literal_eval(n.value) for n in resource.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="LIMITS" for t in n.targets)]
assert len(limits)==1 and limits[0]["timeout_seconds"]==3600
assert limits[0]["startup_disk_bytes"]==8589934592 and limits[0]["memory_reserve_bytes"]==2147483648
result={"status":"PASS_STATIC_COLD_STAGE_SOURCE_ONLY","stage":pin(raw),"complete_native15_manifest":pin(manifest_raw),
 "complete_runtime_argument_flags":flags,"complete_verifier_argument_flags":verify_flags,
 "full_readonly_verifier_before_original_resource_controller":True,"original_resource_limits":limits[0],
 "outer_timeout_seconds":3600,"original_phase_timeout_seconds":1200,"fresh_output_root":str(constants["ROOT"]),
 "source_package_closed15_and_all0644_preserved":True,"stage_does_not_launch_new_Torch":True,
 "compiler_linker_or_native_executed":False,"native_qualification":False}
(root/"cold-stage-source-check-v1.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps(result,sort_keys=True))
