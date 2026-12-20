from pathlib import Path
import ast,hashlib,json
ROOT=Path(__file__).resolve().parent
PARENT=Path('/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2')
NEW=Path('/tmp/HeptaTorch-scan3924-rank5-view-audit-H-v3')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def main():
 source=NEW/'source';source.mkdir(parents=True,exist_ok=False)
 diag=ROOT/'one-unit-diagnostic-v1'
 for n in ('before.hepta','after.hepta','inverse.json'):(source/n).write_bytes((diag/n).read_bytes())
 parent=(PARENT/'source/check.py').read_bytes();assert pin(parent)==dict(bytes=23704,sha256='c498541d57b6a755f11a2a8277aacdae0d83a13f16900f8c488bd82f33661a28')
 (source/'parent-check.py').write_bytes(parent)
 header='''"""Admit the rank-five F64 view audit repair through the entire original source chain."""
from pathlib import Path
import argparse, ast, hashlib, importlib.util, json, os, re, stat, sys
HERE=Path(__file__).resolve().parent
NEW=HERE.parent
PARENT=Path('/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2')
ORIGINAL=Path('/tmp/HeptaTorch-scan3924-native-H-v2')
NAME='to_view_audit'
FULL_BEFORE=dict(bytes=12853780,sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')
PROJECTED_BEFORE=dict(bytes=11712801,sha256='b9c10233f38dcdc5ecff2f7f7e70978937e1d748e7b1cebcf2a5bb70119a0e34')
MANIFEST_BEFORE=dict(bytes=5578,sha256='bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30')
FULL_AFTER=dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')
INPUTS={}

'''.encode()
 helpers=parent[parent.index(b'def need('):parent.index(b'def closed(')]
 checker=header+helpers+(ROOT/'check-template.py').read_bytes();ast.parse(checker);(source/'check.py').write_bytes(checker)
 builder=(PARENT/'source/build-paired.py').read_bytes();assert pin(builder)==dict(bytes=10204,sha256='8b74018ffdfc516326ff311925fdc76eb37424e5456a4e160bd1e5b8bbe4ef88')
 (source/'parent-build-paired.py').write_bytes(builder)
 pairs=[('"""Build the complete F64 audit-tail successor twice with unchanged native validation."""','"""Build the complete rank-five view audit successor twice with unchanged native validation."""'),('index["schema"]=="heptatorch.scan3924.audit-tail-source.v1"','index["schema"]=="heptatorch.scan3924.rank5-view-audit-source.v3"'),('dict(bytes=12853780,sha256="66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863")','dict(bytes=12854503,sha256="41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398")'),('parent_manifest_sha256="89499f968c7d0d509df0757758f6fbbf17d25c06cf22fbde5e19d038f26b2fb5"','parent_manifest_sha256="bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30"'),('gate["status"]=="PASS_COMPLETE_PARENT_AND_SINGLE_AUDIT_TAIL_SOURCE_ONLY"','gate["status"]=="PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY"'),('gate["changed_functions"]==["f64_dtype_audit"]','gate["changed_functions"]==["to_view_audit"]')]
 derived=builder;edits=[]
 for before,after in pairs:
  assert derived.count(before.encode())==1;derived=derived.replace(before.encode(),after.encode(),1);edits.append(dict(before=before,after=after,count=1))
 inverse=derived
 for e in reversed(edits):assert inverse.count(e['after'].encode())==1;inverse=inverse.replace(e['after'].encode(),e['before'].encode(),1)
 assert inverse==builder;ast.parse(derived);(source/'build-paired.py').write_bytes(derived)
 (source/'build-paired-inverse.json').write_bytes(encode(dict(schema='heptatorch.scan3924.rank5-paired-builder-inverse.v3',before=pin(builder),after=pin(derived),edits=edits,whole_original_inverse=True)))
 files={p.name:pin(p.read_bytes())for p in sorted(source.iterdir())};index=encode(dict(schema='heptatorch.scan3924.rank5-view-audit-source.v3',files=files));(source/'source-index.json').write_bytes(index)
 transport=dict(root=str(NEW),source_index=pin(index),files={p.name:p.read_text()for p in sorted(source.iterdir())})
 (ROOT/'v3-source-transport.json').write_bytes(encode(transport));print(json.dumps(dict(root=str(NEW),files=len(files)+1,index=pin(index),checker=pin(checker),builder=pin(derived)),sort_keys=True),flush=True)
if __name__=='__main__':main()
