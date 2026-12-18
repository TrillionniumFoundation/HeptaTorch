#!/usr/bin/env python3
"""Repair only the partial-clone Git tree publication phase; retain all input gates."""
from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parent
old = (ROOT / 'actual-v4-program.py').read_bytes()
assert len(old) == 12863 and hashlib.sha256(old).hexdigest() == '7bf9911f5d0fde2f52744c998c1fe606ec2dd935074b448138d061455261ec32'
text = old.decode()
edits = []


def change(label, before, after):
    global text
    assert text.count(before) == 1, (label, text.count(before))
    offset = text.index(before)
    edits.append(dict(label=label, offset=offset, old=before, new=after))
    text = text[:offset] + after + text[offset + len(before):]


helpers = '''def parse_git_tree(raw):
 result={}
 for item in raw.split(b'\\0'):
  if not item:continue
  metadata,name=item.split(b'\\t',1);mode,kind,sha=metadata.decode().split();name=name.decode()
  assert name not in result and len(sha)==40 and all(c in '0123456789abcdef'for c in sha)
  result[name]=(mode,kind,sha)
 return result
def verify_local_blobs(raw,entries,uploads):
 at=0
 for row in entries:
  end=raw.index(b'\\n',at);header=raw[at:end]
  data=uploads[row['path']]
  assert header==('%s blob %d'%(row['sha'],len(data))).encode(),'complete owned blob header'
  start=end+1;finish=start+len(data)
  assert raw[start:finish]==data and raw[finish:finish+1]==b'\\n','every complete owned blob payload'
  at=finish+1
 assert at==len(raw),'complete owned blob EOF'
 return True
'''
change('fresh-output-root', "O=Path('/tmp/heptatorch-bound2962-full408-git-publication-c10d-v4')", "O=Path('/tmp/heptatorch-bound2962-full408-git-publication-c10d-v5')")
change('strict-complete-Git-object-readers', "snapshots={}\n", helpers + "snapshots={}\n")

preserve = ''' previous_v4=Path('/tmp/heptatorch-bound2962-full408-git-publication-c10d-v4')
 previous_report=read(previous_v4/'report.json')
 assert pin(previous_report)==dict(bytes=52296,sha256='7be2d7b87151cd0777531f090bf8416a93d0461b668b69f743e719cc065a03ff')
 previous_result=json.loads(previous_report)
 assert previous_result['status']=='FAIL'and previous_result['ref_changed']is False and previous_result['ref_change_status']=='not_requested'and previous_result['files']==119 and previous_result['total_bytes']==3103455
 failed_manifest={};failed_archive=io.BytesIO()
 with zipfile.ZipFile(failed_archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as archive:
  for path in sorted(previous_v4.iterdir()):
   if path.name=='git':continue
   b=read(path);mode=stat.S_IMODE(path.stat().st_mode)
   info=zipfile.ZipInfo(path.name,date_time=(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|mode)<<16;info.compress_type=zipfile.ZIP_DEFLATED
   archive.writestr(info,b);failed_manifest[path.name]=dict(**pin(b),mode=mode)
 failed_zip=failed_archive.getvalue()
 with zipfile.ZipFile(io.BytesIO(failed_zip))as archive:
  assert len(archive.infolist())==len(failed_manifest)and set(archive.namelist())==set(failed_manifest)
  for info in archive.infolist():
   row=failed_manifest[info.filename];assert pin(archive.read(info))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(info.external_attr>>16)==row['mode']
  assert archive.testzip()is None
 uploads[R+'normal-git-v4-failure/complete-process-originals.zip']=failed_zip
 uploads[R+'normal-git-v4-failure/complete-process-manifest.json']=(json.dumps(dict(schema='heptatorch.normal-git-v4.complete-process-log-custody.v1',archive=pin(failed_zip),files=failed_manifest,excluded_subtree='git',scope='Every complete original top-level process log, script, payload and report; the bare Git object store is excluded.',original_result='FAIL',original_ref_change_requested=False,native_rerun=False),sort_keys=True,indent=2)+'\\n').encode()
'''
change('preserve-all-failed-v4-process-originals', ' import os,signal\n', preserve + ' import os,signal\n')
change('entire-local-owned-blob-readback', ' succeeded=False\n', ''' local_blobs,unused,local_terminal=command('verify-all-owned-blob-bytes',['--git-dir='+str(repository),'cat-file','--batch'],('\\n'.join(row['sha']for row in entries)+'\\n').encode())
 assert verify_local_blobs(local_blobs,entries,uploads)
 result['whole_owned_local_object_readback_complete']=True
 succeeded=False
''')
old_parse = "  existing={}\n  for item in listing.split(b'\\0'):\n   if item:\n    metadata,name=item.split(b'\\t',1);mode,kind,sha=metadata.decode().split();existing[name.decode()]=(mode,kind,sha)\n"
change('complete-base-tree-parser', old_parse, '  existing=parse_git_tree(listing)\n')
change('partial-clone-existing-object-references', "command(label+'write-tree',['--git-dir='+str(repository),'write-tree'])", "command(label+'write-tree',['--git-dir='+str(repository),'write-tree','--missing-ok'])")
change('exact-whole-result-tree-equality', '  tree=stdout.decode().strip();assert len(tree)==40\n', '''  tree=stdout.decode().strip();assert len(tree)==40
  after_listing,unused,after_terminal=command(label+'complete-tree-after',['--git-dir='+str(repository),'ls-tree','-r','-z','--full-tree',tree])
  wanted=dict(existing);wanted.update({row['path']:(row['mode'],row['type'],row['sha'])for row in entries})
  assert parse_git_tree(after_listing)==wanted,'entire base tree preserved with only the exact owned additions'
  result['entire_base_and_candidate_tree_exactly_verified']=True
''')
raw = text.encode()
compile(raw, '<v5-standard-Git-publisher>', 'exec', dont_inherit=True, optimize=0)
back = raw
for edit in reversed(edits):
    at = edit['offset']; before = edit['old'].encode(); after = edit['new'].encode()
    assert back[at:at + len(after)] == after
    back = back[:at] + before + back[at + len(after):]
assert back == old
prefix = "try:\n whole=read(M/'report.json')"
original_checks = old.decode().split(prefix, 1)[1].split(' import os,signal\n', 1)[0]
new_checks = text.split(prefix, 1)[1].split(' previous_v4=Path(', 1)[0]
assert original_checks == new_checks
(ROOT / 'actual-v5-program.py').write_bytes(raw)
(ROOT / 'v5-to-v4-whole-source-inverse.json').write_text(json.dumps(edits, sort_keys=True, indent=2) + '\n')
report = dict(status='PASS_COMPLETE_V5_TO_V4_SOURCE_INVERSE_AND_UNCHANGED_ORIGINAL_INPUT_GATES_ONLY', basis=dict(bytes=len(old),sha256=hashlib.sha256(old).hexdigest()),candidate=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),complete_inverse=True,original_full408_and311_input_gate_bytes_unchanged=True,edits=len(edits),new_Git_executed=False,native_executed=False,Torch_executed=False)
(ROOT / 'v5-source-report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
print(json.dumps(report))
