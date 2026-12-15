import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=HERE/'metadata2075-draft-v1'
NEW=HERE/'metadata2075-draft-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def main():
 assert not NEW.exists();NEW.mkdir()
 before=(OLD/'build-numerics.js').read_text();after=before
 oldblock='''   h.branch(h.cmp("eq",h.env.policy,h.c(1)),"accumulate",commitArgs,"bump",commitArgs);
   h.block("bump",[U("s","mutbuf"),U("root"),U("seed"),U("floor"),U("leaf"),U("contribution")]);
   ok(h,"bump_version",h.env.s,h.env.contribution);
   h.jump("accumulate",Object.values(h.env));'''
 newblock='''   h.branch(h.cmp("eq",h.env.policy,h.c(1)),"accumulate",commitArgs,"bump",Object.values(h.env));
   h.block("bump",[U("s","mutbuf"),U("root"),U("seed"),U("floor"),U("leaf"),U("contribution"),U("policy")]);
   ok(h,"bump_version",h.env.s,h.env.contribution);
   const afterBumpArgs=[h.env.s,h.env.root,h.env.seed,h.env.floor,h.env.leaf,h.env.contribution];
   h.branch(h.cmp("eq",h.env.policy,h.c(2)),"bump_again",afterBumpArgs,"accumulate",afterBumpArgs);
   h.block("bump_again",[U("s","mutbuf"),U("root"),U("seed"),U("floor"),U("leaf"),U("contribution")]);
   ok(h,"bump_version",h.env.s,h.env.contribution);
   h.jump("accumulate",Object.values(h.env));'''
 edits=[
 ('// DRAFT pending probe42. 0 invalid; 1 canonical V0; 2 canonical V1; 3 leaf strides V1.',
  '// 0 invalid; 1 canonical V0; 2 canonical V2; 3 leaf strides V1; 4 canonical V1. Single empty edge remains source-derived.'),
 ('h.ret(h.v("select",[h.cmp("eq",h.word(h.env.edge,8),h.c(0)),h.c(1),h.c(3)]));',
  'h.ret(h.v("select",[h.cmp("eq",h.word(h.env.edge,8),h.c(0)),h.c(4),h.c(3)]));'),
 ('// Source-derived CPU ready-queue ordering. Not yet an observed probe result.',
  '// CPU ready-queue source ordering; actual probe42 verifies the fixed depth/order cells, not every graph.'),
 (oldblock,newblock)]
 for old,new in edits:
  assert after.count(old)==1,(old,after.count(old));after=after.replace(old,new)
 reverse=after
 for old,new in reversed(edits):
  assert reverse.count(new)==1;reverse=reverse.replace(new,old)
 assert reverse==before
 (NEW/'build-numerics.js').write_text(after)
 for name in ('parent-build-core.js','typed-ssa-check.js'):
  raw=(OLD/name).read_bytes();(NEW/name).write_bytes(raw);assert (NEW/name).read_bytes()==raw
 inverse=dict(before=before,after=after,edits=[dict(before=a,after=b)for a,b in edits],whole_inverse=True,
  parent=pin(before.encode()),candidate=pin(after.encode()),
  semantic_changes=['empty-first direct-leaf fanin has canonical Version2, not1','standalone empty leaf edge uses zero_ allocation Version1, still source-only until independent observation'],
  unchanged=['all arithmetic and geometry validation','all GC and Owner rollback paths','original30 and original42 inputs','2075 draft1 actual preserved'])
 (NEW/'generator-inverse.json').write_text(json.dumps(inverse,sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(generator=pin(after.encode()),edits=len(edits)),sort_keys=True))
if __name__=='__main__':main()
