from pathlib import Path
import hashlib,json,urllib.request
url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/115aec2b81f3fb28511a5283894e8b0cd6288614/tools/current_runtime/mse_native_node3619_v4/evidence/paired-Primary-preparation-v1/bootstrap.py"
root=Path("/tmp/HeptaTorch-root-mse3619-github-cold-stage-v1")
root.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
with urllib.request.urlopen(url,timeout=120) as response:
 raw=response.read(534633)
assert pin(raw)==dict(bytes=534632,sha256="9d6ca6edb8e3bb6f99bac56b351371272c43d000ca4e6eec3159a9a849076f43"),"whole immutable published bootstrap"
(root/"upstream-Primary-bootstrap.py").write_bytes(raw)
changes=[
('ROOT=Path("/workspace/HeptaTorch-mse-loss3619-native-Primary-v1")','ROOT=Path("/tmp/HeptaTorch-mse-loss3619-native-H-v1")'),
('PARENT=Path("/tmp/HeptaTorch-root-recovery-v1/l1-v3-source-admission/aggregate.hepta")','PARENT=Path("/tmp/HeptaTorch-l1-loss3602-native-H-v3/native-sampled-v1/build/source/aggregate.hepta")'),
('BUILDER=Path("/tmp/HeptaTorch-root-recovery-v1/core3670-checkout-v1/tools/current_runtime/combined_core3670_v3/frozen-builder")','BUILDER=Path("/tmp/HeptaTorch-combined-core3646-native-H-v2/package/frozen-builder")'),
('TOOLCHAIN=Path("/run/heptatorch-core3670-recovered-toolchain-for-root-v1")','TOOLCHAIN=Path("/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/native-first/toolchain")'),
('SUPERVISOR=Path("/workspace/HeptaTorch-root-completed-artifacts-v1/l1-success-archive-v1/primary-replay/success/native/observed/sampler-repository/tests/current_runtime_process.py")','SUPERVISOR=Path("/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/sampler-repository/tests/current_runtime_process.py")')]
text=raw.decode()
for before,after in changes:
 assert text.count(before)==1
 text=text.replace(before,after)
candidate=text.encode()
assert pin(candidate)==dict(bytes=534599,sha256="40047944b5c35e2bc0883d0a9e0edc26b8cc555ca300730fdde5c628aa99eec8"),"complete exact H bootstrap"
inverse=text
for before,after in reversed(changes):
 assert inverse.count(after)==1
 inverse=inverse.replace(after,before)
assert inverse.encode()==raw
target=root/"H-bootstrap.py";target.write_bytes(candidate)
assert target.read_bytes()==candidate and (root/"upstream-Primary-bootstrap.py").read_bytes()==raw
proof=dict(schema="heptatorch.mse3619.immutable-published-bootstrap-stage.v1",status="PASS_COMPLETE_PINNED_STAGE",source_url=url,source_commit="115aec2b81f3fb28511a5283894e8b0cd6288614",original=pin(raw),derived=pin(candidate),changes=[dict(before=a,after=b,count=1) for a,b in changes],whole_original_inverse=True,only_five_absolute_host_paths_changed=True)
(root/"stage-proof.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:proof[k] for k in ("status","original","derived","whole_original_inverse")}),flush=True)
exec(compile(candidate,str(target),"exec"),{"__name__":"__main__","__file__":str(target)})

