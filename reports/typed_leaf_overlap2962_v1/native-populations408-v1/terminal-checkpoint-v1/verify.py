import base64,gzip,hashlib,io,json,lzma,stat,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
packet=json.loads((ROOT/'remote-readback.json').read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
data={};rows=[]
for e in packet['entries']:
 b=base64.b64decode(''.join(e['remote']['content'].split()),validate=True)
 assert pin(b)=={k:e[k]for k in('bytes','sha256')}and git(b)==e['sha']==e['remote']['sha']
 p=Path(e['path']);assert not p.is_absolute()and '..'not in p.parts
 target=ROOT/'repository'/p;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open('xb')as f:f.write(b)
 target.chmod(0o644);data[e['path']]=b
 rows.append(dict(path=e['path'],sha=e['sha'],**pin(b),whole_remote_read_equal=True))
OLD='reports/typed_leaf_overlap2954_v1/native216-v1/complete-originals-v1/'
manifest=json.loads(data[OLD+'archive-xz/manifest.json']);parts=[]
for e in manifest['parts']:
 b=data[e['path']];assert sum(map(len,parts))==e['offset']and pin(b)=={k:e[k]for k in('bytes','sha256')};parts.append(b)
compressed=b''.join(parts);assert pin(compressed)==manifest['original_xz']
decoder=lzma.LZMADecompressor();archive=decoder.decompress(compressed)
assert decoder.eof and not decoder.unused_data and pin(archive)==manifest['original_zip']
inventory=json.loads(data[OLD+'complete-file-manifest.json'])
with zipfile.ZipFile(io.BytesIO(archive))as z:
 assert len(z.infolist())==len(inventory)==311 and set(z.namelist())==set(inventory)
 for entry in z.infolist():
  b=z.read(entry);expected=inventory[entry.filename]
  assert pin(b)=={k:expected[k]for k in('bytes','sha256')}and stat.S_IMODE(entry.external_attr>>16)==expected['mode']
 assert z.testzip()is None
assert manifest['original_native_result']=='FAIL'and manifest['numerical_rerun']is False
def sdk(raw):
 value=json.loads(raw)
 while isinstance(value,dict)and isinstance(value.get('content'),list):
  value=json.loads(next(x['text']for x in value['content']if x.get('type')=='text'))
 return value
prefix='reports/typed_leaf_overlap2962_v1/native-populations408-v1/source/evidence/native-results/'
jobs={108:'1a28783b1f2-774e-4441',216:'1a2878476d3-774e-4446',84:'1a2878550a8-774e-444d'}
groups=[]
for count,frames in((108,4536),(216,9288),(84,3612)):
 folder=prefix+f'full{count}/'
 report=json.loads(data[folder+'report.json']);terminal=json.loads(data[folder+'terminal.json']);progress=json.loads(data[folder+'actual/progress.json'])
 ht=sdk(data[folder+'original-terminal-sdk.json']);streams=sdk(data[folder+'original-streams-sdk.json'])
 assert report['status']==f'PASS_BOUND_FULL{count}_NATIVE_REFERENCE_GATE'and report['cases']==count and report['whole_binding_equal']is True
 assert report['binding_before']==report['binding_after']==dict(bytes=4642651,sha256='f7085f04e423c03182bbbb6460b4cbddd1fdbc6f4d457774d6b9c72496570c8c')
 assert report['native']==dict(bytes=11214848,sha256='40d102f58658476186b557f30316b40e307d4fa12bc8315e8edfc09d72dd2625')
 assert terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr']['bytes']==0 and not terminal['timed_out']
 assert progress==dict(cases_completed=count,failures=[],frames=frames)
 assert ht['job_id']==jobs[count]and ht['state']=='succeeded'and ht['exit_code']==0 and ht['output_complete']and ht['output_durable']
 assert streams['job_id']==jobs[count]and streams['stdout']['eof']and streams['stderr']['eof']and streams['stderr']['size']==0
 for name in('stdout','stderr'):
  assert ht['log_bytes'][name]['stored']==ht['log_bytes'][name]['seen']==streams[name]['size']
 groups.append(dict(cases=count,backwards=3*count,frames=frames,job_id=jobs[count],complete_terminal_and_EOF=True,whole_binding_equal=True,numerical_report=report['report']))
result=dict(schema='heptatorch.c10d.partial-transport-complete-object-readback.v1',status='PASS_ALL50_REMOTE_OBJECTS_ORIGINAL311_ARCHIVE_AND_ALL408_NATIVE_TERMINALS',review_commit=packet['ref'],files=len(rows),bytes=sum(r['bytes']for r in rows),entries=rows,original2954_archive=dict(members=311,xz=pin(compressed),zip=pin(archive),all_member_bytes_modes_CRC_and_EOF=True,result='FAIL_RETAINED',numerical_rerun=False),actual2962_groups=groups,cases=408,backwards=1224,frames=17436,complete408_original_corpus_transport_closed=False,complete408_source_transport_closed=False,original876_qualified_here=False,dual168_native_qualified_here=False,full_pytorch_rewrite_complete=False,new_Torch_or_HIA_executed=False)
(ROOT/'verification.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
(ROOT/'original2954-complete-originals.zip.xz').write_bytes(compressed)
print(json.dumps({k:result[k]for k in('status','files','bytes','cases','backwards','frames','complete408_original_corpus_transport_closed','new_Torch_or_HIA_executed')},sort_keys=True))
