from pathlib import Path
import ast,base64,gzip,hashlib,json
R=Path("/tmp/HeptaTorch-root-recovery-v1");G=R/"mse3619-Primary-preparation-v1";G.mkdir(exist_ok=False)
P=R/"mse3619_native_cold_v4"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
old=(R/"mse3608-H-preparation-v1/controller-template.py").read_bytes();text=old.decode();changes=[]
def edit(before,after):
 global text
 count=text.count(before);need(count>0,"one complete controller change "+before);text=text.replace(before,after);changes.append(dict(before=before,after=after,count=count))
edit("3608","3619")
edit('ROOT=Path("/tmp/HeptaTorch-mse-loss3619-native-H-v1")','ROOT=Path("/workspace/HeptaTorch-mse-loss3619-native-Primary-v1")')
edit('SOURCE={"bytes":11638206,"sha256":"99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b"}','SOURCE={"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"}')
edit('PARENT=Path("/tmp/HeptaTorch-l1-loss3602-native-H-v3/native-sampled-v1/build/source/aggregate.hepta")','PARENT=Path("/tmp/HeptaTorch-root-recovery-v1/l1-v3-source-admission/aggregate.hepta")')
edit('BUILDER=Path("/tmp/HeptaTorch-combined-core3646-native-H-v2/package/frozen-builder")','BUILDER=Path("/tmp/HeptaTorch-root-recovery-v1/core3670-checkout-v1/tools/current_runtime/combined_core3670_v3/frozen-builder")')
edit('TOOLCHAIN=Path("/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/native-first/toolchain")','TOOLCHAIN=Path("/run/heptatorch-core3670-recovered-toolchain-for-root-v1")')
edit('SUPERVISOR=Path("/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/sampler-repository/tests/current_runtime_process.py")','SUPERVISOR=Path("/workspace/HeptaTorch-root-completed-artifacts-v1/l1-success-archive-v1/primary-replay/success/native/observed/sampler-repository/tests/current_runtime_process.py")')
edit('len(package["files"])==62','len(package["files"])==130')
edit('files=62','files=130')
derived=text.encode();back=text
for c in reversed(changes):
 need(back.count(c["after"])==c["count"],"complete controller inverse count");back=back.replace(c["after"],c["before"])
need(back.encode()==old,"all original controller bytes inverse")
for var in ("BAD",):
 def value(raw):return [ast.dump(n.value,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==var for t in n.targets)]
 need(value(old)==value(derived),"original failure predicates")
for literal in ('phase("controller-verification",','],1200)','phase("resource-process",argv,4000)'):
 need(old.decode().count(literal)==text.count(literal)>0,"original phase gates unchanged")
files={}
for p in sorted(P.rglob("*")):
 if p.is_file():
  b=p.read_bytes();files[str(p.relative_to(P))]=dict(pin=pin(b),data=base64.b64encode(b).decode())
need(len(files)==130,"complete frozen production package")
raw=json.dumps(dict(files=files),sort_keys=True,separators=(",",":")).encode()
packed=gzip.compress(raw,mtime=0);need(gzip.decompress(packed)==raw,"whole packed input identity")
payload=base64.b64encode(packed).decode();need(text.count("__PAYLOAD__")==1,"one complete payload binding")
bootstrap=text.replace("__PAYLOAD__",payload).encode();ast.parse(bootstrap)
for name,b in (("basis-controller.py",old),("controller-template.py",derived),("bootstrap.py",bootstrap)):
 (G/name).write_bytes(b)
inverse=dict(schema="heptatorch.mse3619.Primary-controller-whole-inverse.v1",original=pin(old),derived=pin(derived),changes=changes,whole_original_byte_inverse=True,original_timeouts_and_failure_predicates_unchanged=True)
(G/"controller-inverse.json").write_text(json.dumps(inverse,sort_keys=True,indent=2)+"\n")
proof=dict(schema="heptatorch.mse3619.Primary-complete-package.v1",bootstrap=pin(bootstrap),template=pin(derived),files=len(files),payload=pin(packed),whole_package=pin(raw),root="/workspace/HeptaTorch-mse-loss3619-native-Primary-v1",native_execution_started=False)
(G/"packing-proof.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps(proof))

