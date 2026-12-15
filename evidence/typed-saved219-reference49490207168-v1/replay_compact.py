"""Whole original reference36 replay with explicit archive path projection; no product execution."""
from pathlib import Path,PurePosixPath
import hashlib,json,types,sys
R=Path('/dev/shm/heptatorch_runtime_saved36_reference_49490207168_v1')
O=R/'original-regular';M=json.loads((R/'original-manifest.json').read_bytes())
ROWS={x['path']:x for x in M['members']}
ROOTS={PurePosixPath(v):k for k,v in M['source_roots'].items()}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def local(original):
 p=PurePosixPath(str(original))
 assert p.is_absolute()and '..'not in p.parts
 matches=[(r,n)for r,n in ROOTS.items()if p==r or r in p.parents]
 assert len(matches)==1,('only two complete original archive roots',str(p))
 r,n=matches[0];q=O/n/p.relative_to(r)
 assert q.is_relative_to(O)
 return q
class ArchivePath:
 def __init__(self,p):self.p=PurePosixPath(str(p))
 def __str__(self):return str(self.p)
 def __fspath__(self):return str(self.p)
 def __truediv__(self,v):return ArchivePath(self.p/str(v))
 def __eq__(self,v):return str(self)==str(v)
 def __hash__(self):return hash(str(self))
 @property
 def parent(self):return ArchivePath(self.p.parent)
 @property
 def name(self):return self.p.name
 @property
 def parts(self):return self.p.parts
 def is_absolute(self):return self.p.is_absolute()
 def relative_to(self,v):return self.p.relative_to(str(v))
 def resolve(self,strict=False):
  q=local(self)
  if strict:assert q.resolve(strict=True)==q
  return self
 def lstat(self):return local(self).lstat()
 def is_symlink(self):return local(self).is_symlink()
 def open(self,*args,**kw):return local(self).open(*args,**kw)
 def iterdir(self):
  for q in local(self).iterdir():yield self/q.name
 def rglob(self,pattern):
  for q in local(self).rglob(pattern):yield self/q.relative_to(local(self)).as_posix()
def source(rel,sha):
 p=O/'workspace'/rel;b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==sha
 member=ROWS['workspace/'+rel];assert pin(b)==dict(bytes=member['size'],sha256=member['sha256'])
 return b
support_rel='tools/ci/typed_saved219_reference_v1/reader/reader_support.py'
reader_rel='tools/ci/typed_saved219_reference_v1/reader/reference_records.py'
sraw=source(support_rel,'e46af51fec5730f84dc72e23d8fcf71fe38f2188e065c75c35973c87417ad191')
rraw=source(reader_rel,'4fc542296b4ef99d60f052a1806847736d0a63fadc10716492abf2281391e7f6')
repository=M['source_roots']['workspace'];temp=M['source_roots']['runner-temp']
support=types.ModuleType('reader_support');support.__file__=repository+'/'+support_rel
exec(compile(sraw,support.__file__,'exec',dont_inherit=True,optimize=0),support.__dict__)
sys.modules['reader_support']=support
reader=types.ModuleType('saved_reference_original_archive_reader');reader.__file__=repository+'/'+reader_rel
exec(compile(rraw,reader.__file__,'exec',dont_inherit=True,optimize=0),reader.__dict__)
# Only physical path lookup is projected. Original argv/provenance strings and all reader bodies remain exact.
support.Path=ArchivePath;reader.Path=ArchivePath
inputs=support.Inputs()
observations,proof=reader.read_all(temp+'/typed-saved219-reference-ci/saved-reference',repository,inputs)
actual=inputs.recheck()
for original,v in actual.items():
 rel=local(original).relative_to(O).as_posix();row=ROWS[rel]
 assert row['kind']=='file'and v['bytes']==row['size']and v['sha256']==row['sha256']
result=dict(schema='heptatorch.saved36.original213.compact-reader-replay.v1',
 status='PASS_UNCHANGED_REFERENCE36_READER_FROM_COMPLETE_COMPACT',
 original_run=49490207168,artifact=16857392936,original_head='674fd69a248df58d82b22681ee6fe54f86a06f8d',
 source_readers={support_rel:pin(sraw),reader_rel:pin(rraw)},proof=proof,
 inputs_current_physical_metadata=actual,original_path_roots=M['source_roots'],
 all_original_provenance_strings_and_reader_bodies_unchanged=True,
 local_physical_identity_is_current_materialization_not_historical=True,
 full_installed12567_member_bodies_not_present_in_compact=True,
 original_23_records_complete=True,Torch_executed=False,native_executed=False)
with(R/'reader-result.json').open('x')as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
with(R/'complete-observations.json').open('x')as f:f.write(json.dumps(observations,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status=result['status'],counts=proof['counts'],whole_inputs=len(actual),
 original_processes=len(proof['original_processes']),proof_pin=pin((R/'reader-result.json').read_bytes()),
 observations_pin=pin((R/'complete-observations.json').read_bytes()),Torch_executed=False,native_executed=False),sort_keys=True))

