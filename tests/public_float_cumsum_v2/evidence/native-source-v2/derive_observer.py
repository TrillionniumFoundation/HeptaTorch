from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parent
P = ROOT / 'observer-v2'


def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def save(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, indent=2) + '\n')


old_lock_raw = (P / 'source-lock.json').read_bytes()
old_lock = json.loads(old_lock_raw)
assert pin(old_lock_raw) == dict(bytes=2418, sha256='d1521aa4be663efec0c55a793696f42c9e793c88a4260b86f7b24cf3f0ef93b4')
(P / 'basis/source-lock-v1.json').write_bytes(old_lock_raw)
records = []


def derive(name, edits):
    old = (P / name).read_bytes(); text = old.decode(); changes = []
    basis = 'basis/' + name.replace('.', '_v1.')
    assert not (P / basis).exists()
    (P / basis).write_bytes(old)
    for before, after in edits:
        count = text.count(before)
        assert count and before != after and after not in text, (name, before)
        text = text.replace(before, after)
        changes.append(dict(before=before, after=after, count=count))
    restored = text
    for e in reversed(changes):
        assert restored.count(e['after']) == e['count']
        restored = restored.replace(e['after'], e['before'])
    assert restored.encode() == old
    raw = text.encode(); (P / name).write_bytes(raw)
    records.append(dict(basis_file=basis, derived_file=name, basis=pin(old), derived=pin(raw), changes=changes))


derive('common.py', [
    ('6008bd176cd43fba37325c0307fe43ec8e7fbe2a07879d2a6c7b351c7658e940',
     'b1fbc335bc28135e89211bf99328786d4a7cd0129de33cc85c225179f16d0eed'),
    ('SOURCE_BYTES=11631346', 'SOURCE_BYTES=11633942'),
    ('heptatorch.public-cumsum224.native-source.v1', 'heptatorch.public-cumsum224.native-source.v2'),
])
derive('cold_admission.py', [
    ('CANDIDATE=dict(bytes=11631346,sha256=common.SOURCE)',
     'CANDIDATE=dict(bytes=11633942,sha256=common.SOURCE)'),
    ('PACKAGE_MANIFEST=dict(bytes=4448,sha256="94cd17ed17ebc10a408ebd82565b42bff63c6c11d2e0bb2e9298b39c6adcd245")',
     'PACKAGE_MANIFEST=dict(bytes=6646,sha256="cbbebf83d2f5930c9b3856857373ca1368ec94d50d06647a706288c29eb68fdf")'),
    ('3604', '3607'),
    ('len(manifest["files"])==28', 'len(manifest["files"])==41'),
    ('len(inverse_proof["records"])==4', 'len(inverse_proof["records"])==6'),
])
engine = (P / 'engine.py').read_text()
tree = ast.parse(engine)
cls = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Observer'][0]
old_tensor = ast.get_source_segment(engine, [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'tensor'][0])
new_tensor = '''def tensor(self,token):
  q=self.one(147,1,2,token)
  self.check("query public handle",q["value"],token)
  common.need(len(q["payload"])>=112 and len(q["payload"])%8==0,"complete public rank-N query")
  w=struct.unpack("<"+"Q"*(len(q["payload"])//8),q["payload"])
  version,dtype,rank,count,offset,storage,store_token,version_token,mutation,requires,view_flag,base,geometry_token,geometry_bytes=w[:14]
  self.check("query schema",version,1)
  self.check("whole rank-N geometry extent",len(w),14+2*rank)
  common.need(dtype in (0,2,4) and 0<=rank<=8 and requires in (0,1) and view_flag in (0,1),"declared dtype/rank/gradient/view flags")
  width={0:4,2:8,4:8}[dtype];shape=list(w[14:14+rank]);strides=list(w[14+rank:])
  self.check("complete shape product",count,math.prod(shape))
  common.need(store_token>0 and version_token>0,"public Storage and Version handles")
  metadata=self.one(96,token,0)
  self.check("typed metadata return dtype",metadata["value"],dtype)
  self.check("complete typed metadata extent",len(metadata["payload"]),32)
  actual_dtype,actual_width,incarnation,leaf=struct.unpack("<4Q",metadata["payload"])
  self.check("typed metadata dtype and width agree with rank-N query",[actual_dtype,actual_width],[dtype,width])
  common.need(incarnation>0 and leaf in (0,1),"direct actual incarnation and is_leaf fields")
  data=self.one(147,1,3,token)
  self.check("read public handle",data["value"],token)
  self.check("entire logical public byte count",len(data["payload"]),count*width)
  value=dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=count,storage_bytes=storage*width,storage_offset=offset,version=mutation,requires_grad=bool(requires),is_leaf=bool(leaf),logical_hex=data["payload"].hex())
  identity=dict(tensor=token,storage=store_token,version=version_token,base=base,geometry_token=geometry_token,geometry_bytes=geometry_bytes,incarnation=incarnation)
  return value,identity'''
derive('engine.py', [
    (old_tensor, new_tensor),
    ('public_stdio_only=True,raw_memory_access=False',
     'public_stdio_only=True,metadata_opcode=96,direct_is_leaf_query=True,derived_leaf_fields=False,query147_word10="view_flag",raw_memory_access=False'),
])
derive('README.md', [
    ('# Public float cumsum, ordinary224 protocol gate', '# Public float cumsum and rank-N typed metadata, ordinary224 gate v2'),
    ('complete3604-function aggregate (11,631,346 bytes, SHA256 6008bd176cd43fba37325c0307fe43ec8e7fbe2a07879d2a6c7b351c7658e940)',
     'complete3607-function aggregate (11,633,942 bytes, SHA256 b1fbc335bc28135e89211bf99328786d4a7cd0129de33cc85c225179f16d0eed)'),
    ('both complete layers of build/resource controller inverses', 'all three complete layers of build/resource controller inverses'),
    ('Queries compare all11 publicly exposed fields:',
     'The first gate failed all224 initial observations because its decoder treated query147 word10 as is_leaf; that original failure remains unchanged. Word10 is the view flag. This successor reads is_leaf directly from the normal opcode96/mode0 four-word typed metadata response for every rank, and checks its dtype, width, and incarnation. It never derives or substitutes a leaf value.\n\nQueries compare the same all11 publicly exposed fields:'),
])
derive('check_source.py', [
    (' proofs=[inverse(sources,row) for row in records]\n',
     ''' proofs=[inverse(sources,row) for row in records]
 successor=json.loads(sources["observer-inverse.json"])["records"]
 common.need(len(successor)==5,"all five whole observer/admission/checker/documentation inverses")
 proofs.extend(inverse(sources,row) for row in successor)
 old_index=json.loads(sources["basis/source-lock-v1.json"])
 common.need(common.pin(sources["basis/source-lock-v1.json"])==dict(bytes=2418,sha256="d1521aa4be663efec0c55a793696f42c9e793c88a4260b86f7b24cf3f0ef93b4"),"entire original failing gate source index")
 mapping={row["derived_file"]:row["basis_file"] for row in successor}
 for name,want in old_index["files"].items():common.need(common.pin(sources[mapping.get(name,name)])==want,"all17 complete original failing-gate files retained")
 records=records+successor
 abi=common.module(HERE/"abi_checks.py",sources["abi_checks.py"],"public_metadata_observer_ABI_controls").verify()
'''),
    ('common.need(len(controls)==8,"all eight complete-source corruption controls")',
     'common.need(len(controls)==18,"all eighteen complete-source corruption controls")'),
    ('wire=wire_proof,negative_controls=controls,complete_original_resources_preserved=True',
     'wire=wire_proof,negative_controls=controls,direct_metadata_ABI_controls=abi,complete_original_failing_source_preserved=True,complete_original_resources_preserved=True'),
])
assert len(records) == 5
save(P / 'observer-inverse.json', dict(schema='heptatorch.public-cumsum224.direct-metadata-observer.v2', records=records,
    original_failure_job='1a28aa2f9f3-774e-6330', original_reference_and_all224_cases_unchanged=True,
    all11_public_comparison_fields_preserved=True, direct_is_leaf=True, derived_leaf=False))
print(json.dumps(dict(status='PASS_COMPLETE_FIVE_FILE_OBSERVER_INVERSES',records=len(records))))
