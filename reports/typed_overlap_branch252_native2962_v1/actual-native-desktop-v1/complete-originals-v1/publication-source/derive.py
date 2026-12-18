from pathlib import Path
import ast, hashlib, json

ROOT=Path(__file__).resolve().parent
BASIS=Path('/workspace/scratch/c10d27f434b9/corpora-publication-v1/publication.py')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(path,obj):
 with path.open('x') as f:json.dump(obj,f,sort_keys=True,indent=2);f.write('\n')
basis=BASIS.read_bytes()
assert pin(basis)=={'bytes':17287,'sha256':'9a75ac1c63eb57881739243bcf3951d3ca0193cffa5eebb4ce22c8c9dd6c628f'}
data=basis;edits=[]
def edit(old,new):
 global data
 old=old.encode();new=new.encode();assert data.count(old)==1
 at=data.index(old);edits.append({'offset':at,'old':old.decode(),'new':new.decode()});data=data[:at]+new+data[at+len(old):]
edit("O=Path('/tmp/heptatorch-native2962-complete-corpora-git-c10d-v1')\nR='reports/typed_leaf_overlap2962_v1/complete-original-corpora-v1/'", "O=Path('/tmp/heptatorch-branch252-native2962-complete-git-c10d-v1')\nR='reports/typed_overlap_branch252_native2962_v1/actual-native-desktop-v1/complete-originals-v1/'")
start=data.index(b'"""Whole immutable archive admission;')
finish=data.index(b"assert read(Path(__file__))",start)
edit(data[start:finish].decode(),(ROOT/'archive_admission.py').read_text()+'\n')
start=data.index(b' import tempfile\n')
finish=data.index(b' import os,signal\n',start)
edit(data[start:finish].decode(),(ROOT/'admission_block.txt').read_text())
edit('heptatorch.native2962.complete-corpora-publication.v1','heptatorch.branch252-native2962.complete-publication.v1')
edit("  message=b'Preserve complete2962 original168 408 and876 source and numerical corpora\\n\\nRead every frozen archive member and retain complete manifests, original metadata and runtime receipts. Publish bounded Git parts without numerical reruns or broadened qualification.\\n'", "  message=b'Preserve complete native252 original sources cold and Owner corpus\\n\\nRead every frozen ZIP member and retain all original manifests, process receipts and reports. Publish bounded Git parts without numerical reruns or broadened qualification.\\n'")
edit("status='PASS_STANDARD_GIT_PUSH_COMPLETE_ORIGINAL_CORPORA_PENDING_INDEPENDENT_REMOTE_READBACK',complete_frozen_archive_members=59263,complete_case_populations=[168,408,876]", "status='PASS_STANDARD_GIT_PUSH_COMPLETE_NATIVE252_ORIGINALS_PENDING_INDEPENDENT_REMOTE_READBACK',complete_frozen_archive_members=14491,complete_case_populations=[252]")
back=data
for e in reversed(edits):
 at=e['offset'];new=e['new'].encode();assert back[at:at+len(new)]==new
 back=back[:at]+e['old'].encode()+back[at+len(new):]
assert back==basis
forward=basis
for e in edits:
 at=e['offset'];old=e['old'].encode();assert forward[at:at+len(old)]==old
 forward=forward[:at]+e['new'].encode()+forward[at+len(old):]
assert forward==data
ast.parse(data);compile(data,'publication.py','exec')
def bodies(raw):
 tree=ast.parse(raw);lines=raw.splitlines(keepends=True)
 return {node.name:b''.join(lines[node.lineno-1:node.end_lineno]) for node in ast.walk(tree) if isinstance(node,ast.FunctionDef)}
a=bodies(basis);b=bodies(data)
unchanged=['pin','git','parse_git_tree','verify_local_blobs','read','put','dump','reverse','command']
assert all(a[name]==b[name] for name in unchanged)
with (ROOT/'publication.py').open('xb') as f:f.write(data)
with (ROOT/'basis-publication.py').open('xb') as f:f.write(basis)
dump(ROOT/'whole-source-inverse.json',{'schema':'heptatorch.branch252-native2962.publisher-inverse.v1','basis':pin(basis),'derived':pin(data),'edits':edits,'whole_inverse_equal':True,'whole_forward_equal':True,'unchanged_transport_helpers':unchanged,'native_executed':False,'Torch_executed':False,'new_remote_publisher_executed':False})
print(json.dumps({'status':'PASS_PUBLISHER_WHOLE_SOURCE_INVERSE_AND_COMPILE','edits':len(edits),'source':pin(data),'unchanged_transport_helpers':unchanged,'native_executed':False,'Torch_executed':False},sort_keys=True))
