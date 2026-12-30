"""Freeze exact source110 installation input bytes without H operations."""
import ast,hashlib,json,pathlib,tarfile,types
P=pathlib.Path(__file__).resolve().parent;A=P.parent
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def create(n,b):
 p=P/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:p.write_bytes(b)
 assert p.read_bytes()==b
oldraw=(P/'ORIGINAL_canonical_index.json').read_bytes();originraw=(P/'ORIGINAL_origin_index.json').read_bytes();mapraw=(P/'ORIGINAL_member_map.json').read_bytes()
assert pin(oldraw)==dict(bytes=41463,sha256='e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672')
assert pin(originraw)==dict(bytes=41460,sha256='0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e')
assert pin(mapraw)==dict(bytes=96385,sha256='60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d')
old=json.loads(oldraw);oldmap=json.loads(mapraw)
patchraw=(A/'WHOLE_TENSOR_INVERSE.v2.json').read_bytes();manifestraw=(A/'MATCHING_CLIENT_CANDIDATE.v2.json').read_bytes();patch=json.loads(patchraw)
assert pin(patchraw)==dict(bytes=418678,sha256='fa62ed8acaa9730dc5a88d5a12a10e19f0522cf109c41a0039bf49656e50460f')
assert pin(manifestraw)==dict(bytes=6115,sha256='a596abdf71816b504a67a1442c7769fe844cbd3fd130b77103df7cd9ec80353b')
q=dict(schema='r54.matching-inspection.complete110-materialization-request.v1',parent=H,output=H+'/r54-matching-inspection-source110-v1',staging=H+'/r54-matching-inspection-source110-v1.staging',source_index=oldmap['original_source_index'],origin_index=oldmap['original_origin_index'],member_map=dict(path=H+'/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json',**pin(mapraw)),patch_inverse=pin(patchraw),patch_manifest=pin(manifestraw),original_tensor=patch['original'],candidate_tensor=patch['candidate'],index_keys=sorted(old),limits=old['limits'],counts={k:old[k]for k in('functions','blocks','instructions','external_calls','unit_count')},native=dict(path=H+'/r54-c8fd-supervised65-actual-v2/cold/heptatorch',bytes=16773120,sha256='a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef'),original3043=dict(cases_per_client=3043,batches_per_client=24,batch_size=128,last_batch=99,native_and_replay_children_per_client=48,prefix_seconds=600,prefix_memory_max_bytes=4294967296,native_seconds=1200,native_memory_max_bytes=4294967296,capture_seconds=30,replay_seconds=10,all_owner_captures_required=True,all_comparison_predicates_retained=True))
packet=dict(request=q,patch_inverse_utf8=patchraw.decode(),patch_manifest_utf8=manifestraw.decode());packetraw=enc(packet);assert len(packetraw)<1048576
data={q['source_index']['path']:oldraw,q['origin_index']['path']:originraw,q['member_map']['path']:mapraw}
archive=A.parent/'type54-static/SOURCE.tar.xz';assert pin(archive.read_bytes())==dict(bytes=2585348,sha256='4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9')
with tarfile.open(archive,'r:xz')as t:
 members=t.getmembers();assert len(members)==110 and all(m.isfile()for m in members)
 for g,d,count in (('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)):
  assert len(old[g])==count
  for n,r in old[g].items():
   b=t.extractfile(d+'/'+n).read();assert pin(b)=={k:r[k]for k in('bytes','sha256')};data[r['path']]=b
assert len(data)==113
body=(P/'MATERIALIZE_SOURCE110.body.py').read_bytes();m=types.ModuleType('_source110_pure');exec(compile(body,str(P/'MATERIALIZE_SOURCE110.body.py'),'exec'),m.__dict__);m.FROZEN=q
guard={};exec(compile((A/'ORIGINAL_NO_EFFECTS.py').read_bytes(),'original_no_effects','exec'),guard);effects=guard['NoEffects']()
with effects:files,proof=m.derive(lambda r:data[r['path']],packet)
assert not effects.events and effects.stdout.getvalue()==effects.stderr.getvalue()==''
expected={n:pin(b)for n,b in sorted(files.items())}
assert len(files)==120 and proof['whole_reads']==226 and len(proof['whole_input_rows'])==113
constants='\nFROZEN=json.loads('+repr(json.dumps(q,separators=(',',':')))+')\nPACKET_PIN='+repr(pin(packetraw))+'\nEXPECTED_OUTPUTS=json.loads('+repr(json.dumps(expected,separators=(',',':')))+')\n'
assert body.count(b'if __name__=="__main__":main()')==1
source=body.replace(b'if __name__=="__main__":main()',constants.encode()+b'if __name__=="__main__":main()')
ast.parse(source);compile(source,'MATERIALIZE_SOURCE110.py','exec')
for n,b in files.items():
 if not n.startswith('candidate/'):create('expected/'+n,b)
for n,b in [('PACKET.json',packetraw),('REQUEST.json',enc(q)),('EXPECTED_OUTPUTS.json',enc(expected)),('DERIVATION_PROOF.local.json',enc(proof)),('MATERIALIZE_SOURCE110.v2.py',source)]:create(n,b)
create('SOURCE_ADDITIVE_WHOLE_INVERSE.v2.json',enc(dict(schema='r54.matching-inspection.materializer-additive-whole-inverse.v1',before=dict(**pin(b''),whole_utf8=''),after=dict(**pin(source),whole_utf8=source.decode()),edits=[dict(before='',after=source.decode(),offset=0,whole_before=pin(b''),whole_after=pin(source))],whole_forward_equal=True,whole_reverse_equal=True)))
print(json.dumps(dict(source=pin(source),packet=pin(packetraw),outputs=len(files),source_members=110,total_output_bytes=sum(map(len,files.values())),inputs=len(data),reads=proof['whole_reads'],AST=len(proof['python_syntax_rows']),NoEffects_events=effects.events),sort_keys=True))
