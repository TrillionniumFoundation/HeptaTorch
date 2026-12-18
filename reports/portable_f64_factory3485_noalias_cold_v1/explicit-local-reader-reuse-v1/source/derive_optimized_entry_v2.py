from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent
original=(r/'optimized_bind.py').read_bytes()
assert original==(r/'optimized-bind-package-v1/optimized_bind.py').read_bytes()
candidate=original;edits=[]
def edit(before,after):
 global candidate
 x,y=before.encode(),after.encode();assert candidate.count(x)==1
 n=candidate.index(x);edits.append(dict(offset_in_previous=n,before=before,after=after));candidate=candidate[:n]+y+candidate[n+len(x):]
edit('def compare_reference(path,reference,expected_sha):\n    left,right=identity(path),identity(reference)\n',
'''def stream_reference(path,expected_sha):
    before=identity(path)
    need(stat.S_IMODE(before['st_mode'])==0o644,'exact pre-existing reference mode')
    digest=hashlib.sha256();size=0
    with path.open('rb') as stream:
        need({n:getattr(os.fstat(stream.fileno()),n) for n in FIELDS}==before,'opened pre-existing original reference')
        while True:
            chunk=stream.read(1<<20)
            if not chunk:break
            digest.update(chunk);size+=len(chunk)
        need({n:getattr(os.fstat(stream.fileno()),n) for n in FIELDS}==before,'whole pre-existing reference stable')
    need(identity(path)==before and size==before['st_size'] and digest.hexdigest()==expected_sha,'full caller-pinned pre-existing reference')
    return dict(path=str(path),bytes=size,sha256=digest.hexdigest(),mode=0o644,physical_identity=before)

def reference_role(output,reference,expected_sha):
    if reference is None:
        need(expected_sha is None,'no unused reference digest');return None
    need(expected_sha is not None and reference!=output and not output.exists() and not output.is_symlink(),
         'reference exists independently before the new output is created')
    return stream_reference(reference,expected_sha)

def compare_reference(path,reference,expected_record):
    left,right=identity(path),identity(reference)
    need(str(reference)==expected_record['path'] and right==expected_record['physical_identity'],
         'same complete pre-existing reference identity')
    need((left['st_dev'],left['st_ino'])!=(right['st_dev'],right['st_ino']) and path!=reference,
         'new result and original reference are separate actual files')
''')
edit("    need(h1.hexdigest()==h2.hexdigest()==expected_sha,'complete caller-pinned original result')\n",
     "    need(count==expected_record['bytes'] and h1.hexdigest()==h2.hexdigest()==expected_record['sha256'],'complete caller-pinned original result')\n")
edit("    old_mask=os.umask(0o022);directory.mkdir(mode=0o755)\n",
     "    reference_before=reference_role(output,args.original_result_reference,args.expected_original_result_sha256)\n    old_mask=os.umask(0o022);directory.mkdir(mode=0o755)\n")
edit("        explicit_derived_bind_body_executed=False,audit_hooks_removed=False,physical_reads_skipped=False,\n",
     "        derived_reader_main_attempted=False,derived_reader_main_returned_normally=False,\n        original_result_reference_before=reference_before,audit_hooks_removed=False,physical_reads_skipped=False,\n")
edit("        subject.main()\n        evidence['explicit_derived_bind_body_executed']=True\n",
     "        evidence['derived_reader_main_attempted']=True\n        subject.main()\n        evidence['derived_reader_main_returned_normally']=True\n")
edit("compare_reference(output,args.original_result_reference,args.expected_original_result_sha256)",
     "compare_reference(output,args.original_result_reference,reference_before)")
restored=candidate
for e in reversed(edits):
 n=e['offset_in_previous'];a=e['before'].encode();b=e['after'].encode();assert restored[n:n+len(b)]==b;restored=restored[:n]+a+restored[n+len(b):]
assert restored==original
path=r/'optimized_bind_v2.py';assert not path.exists();path.write_bytes(candidate);path.chmod(0o644)
proof=dict(schema='heptatorch.noalias3485.optimized-bind-reference-admission-v2-source.v1',
           original=dict(bytes=len(original),sha256=hashlib.sha256(original).hexdigest()),
           candidate=dict(bytes=len(candidate),sha256=hashlib.sha256(candidate).hexdigest()),edits=edits,
           complete_v1_source_inverse=True,previous_v1_not_executed_on_cold=True,
           reference_bound_before_main=True,partial_main_execution_not_claimed_unexecuted=True)
p=r/'optimized-entry-v2-inverse.json';p.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n');p.chmod(0o644)
print(json.dumps({k:proof[k] for k in ('original','candidate')},sort_keys=True))
