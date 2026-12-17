#!/usr/bin/env python3
"""Small deterministic corruption controls for complete transport bytes only."""
from pathlib import Path
import copy,gzip,hashlib,importlib.util,io,json,tarfile,zipfile
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('common2764_transport_fixture_target',HERE/'read.py')
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
transport,proof=r.load_transport()
OUT=HERE/'fixture-v1'
assert not OUT.exists()
OUT.mkdir()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
def digest(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def writezip(path,files):
    with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_STORED) as z:
        for name,raw in files.items():
            info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=0o100644<<16
            z.writestr(info,raw)
    return path.read_bytes()
original={
 'fixture':dict(type='directory',mode=0o751),
 'fixture/empty':dict(type='file',mode=0o600,**digest(b'')),
 'fixture/payload':dict(type='file',mode=0o640,**digest(bytes(range(256))*4)),
 'fixture/link':dict(type='symlink',mode=0o777,target='payload')}
pax=io.BytesIO()
with tarfile.open(fileobj=pax,mode='w',format=tarfile.PAX_FORMAT) as tar:
    for name,row in original.items():
        info=tarfile.TarInfo(name);info.mode=row['mode'];info.mtime=0;info.uid=info.gid=0
        if row['type']=='directory':info.type=tarfile.DIRTYPE;tar.addfile(info)
        elif row['type']=='symlink':info.type=tarfile.SYMTYPE;info.linkname=row['target'];tar.addfile(info)
        else:
            raw=b'' if name.endswith('empty') else bytes(range(256))*4
            info.size=len(raw);tar.addfile(info,io.BytesIO(raw))
archive=gzip.compress(pax.getvalue(),mtime=0);archive_id=digest(archive)
manifest=gzip.compress(b''.join((json.dumps(dict(path=name,**row),sort_keys=True)+'\n').encode() for name,row in original.items()),mtime=0)
verification=dict(status='PASS_COMPLETE_EVIDENCE_TAR_READBACK',exclusions=['HeptaTorch'],
 all_original_paths_bytes_modes_and_links_retained=True,full_gzip_crc_read=True,original_inputs_unchanged=True,
 archive=archive_id,entries=len(original),files=2,original_bytes=1024)
verify_raw=encoded(verification)
pieces=[archive[i:i+97] for i in range(0,len(archive),97)]
assert 2<=len(pieces)<=16
parts=[];offset=0
for i,b in enumerate(pieces,1):
 parts.append(dict(index=i,offset=offset,filename=f'archive.part-{i:02d}.bin',**digest(b)));offset+=len(b)
split=dict(part_count=len(parts),maximum_part_count=16,parts=parts,source_files=dict(
 archive=archive_id,manifest=digest(manifest),verification=digest(verify_raw)),
 complete_reassembly=dict(**archive_id,complete_ordered_stream_rehashed=True,every_part_completely_rehashed=True))
split_raw=encoded(split)
split_report=dict(status='PASS_COMPLETE_EVIDENCE_SPLIT_AND_REASSEMBLY',parts=parts,original_verification=verification,
 split_manifest=digest(split_raw),complete_reassembly=split['complete_reassembly'])
meta_raws=(manifest,verify_raw,split_raw)
rows=[]
for i,(part,raw) in enumerate(zip(parts,pieces),1):
 path=OUT/f'artifact-{1000+i}.zip'
 rawzip=writezip(path,{part['filename']:raw,**dict(zip(transport.META_NAMES,meta_raws))})
 rows.append(dict(id=1000+i,name=r.NAME+f'part-{i:02d}',size_in_bytes=len(rawzip),digest='sha256:'+r.sha(rawzip),
   expired=False,workflow_run=dict(id=r.RUN,head_sha=r.HEAD)))
receipt=OUT/'receipt.zip'
rawzip=writezip(receipt,dict(zip(r.RECEIPT_MEMBERS,(*meta_raws,encoded(split_report)))))
rows.append(dict(id=2000,name=r.NAME+'receipt',size_in_bytes=len(rawzip),digest='sha256:'+r.sha(rawzip),
 expired=False,workflow_run=dict(id=r.RUN,head_sha=r.HEAD)))
metadata=OUT/'official-fixture.json';metadata.write_bytes(encoded(dict(artifacts=rows)))
inputs=r.inspect_inputs(metadata,receipt,OUT,transport)
actual=transport.read_all(inputs['paths'],inputs['expected'],inputs['metadata'],
 inputs['original_manifest'],inputs['archive'],OUT/'complete-original-byte-readback')
assert actual['entries']==4 and actual['files']==2 and actual['original_bytes']==1024 and actual['archive']==archive_id
controls=[]
def rejected(name,call,expected_fragment=None):
 try:call()
 except (ValueError,AssertionError,OSError,EOFError,zipfile.BadZipFile) as exc:
  if expected_fragment:assert expected_fragment in str(exc),(name,str(exc))
  controls.append(dict(name=name,rejected=True,type=type(exc).__name__,message=str(exc)))
 else:raise AssertionError('corrupt transport accepted: '+name)
wrong=copy.deepcopy(rows);wrong[-1]['digest']='sha256:'+'0'*64
bad=OUT/'wrong-receipt-digest.json';bad.write_bytes(encoded(dict(artifacts=wrong)))
rejected('wrong-official-receipt-digest',lambda:r.inspect_inputs(bad,receipt,OUT,transport),'complete official receipt')
wrongmode=copy.deepcopy(inputs['original_manifest']);wrongmode['fixture/payload']['mode']=0o644
rejected('wrong-complete-original-PAX-mode',lambda:transport.read_all(inputs['paths'],inputs['expected'],
 inputs['metadata'],wrongmode,inputs['archive'],OUT/'wrong-mode-readback'),'entire original path, mode')
corrupt=OUT/'corrupt-raw-part';corrupt.mkdir()
expected=copy.deepcopy(inputs['expected']); paths=list(inputs['paths'])
first=bytearray(pieces[0]);first[0]^=1
path=corrupt/paths[0].name
rawzip=writezip(path,{parts[0]['filename']:bytes(first),**dict(zip(transport.META_NAMES,meta_raws))})
expected[0]['official']['digest']='sha256:'+r.sha(rawzip);expected[0]['official']['size_in_bytes']=len(rawzip);paths[0]=path
rejected('wrong-raw-gzip-byte-even-with-rehashed-wrapper',lambda:transport.read_all(paths,expected,inputs['metadata'],
 inputs['original_manifest'],inputs['archive'],OUT/'wrong-raw-readback'))
bad_split=copy.deepcopy(split);bad_split['parts'][1]['offset']+=1
bad_split_raw=encoded(bad_split);bad_report=copy.deepcopy(split_report)
bad_report['parts']=bad_split['parts'];bad_report['split_manifest']=digest(bad_split_raw)
bad_receipt=OUT/'wrong-offset-receipt.zip'
bad_zip=writezip(bad_receipt,dict(zip(r.RECEIPT_MEMBERS,(manifest,verify_raw,bad_split_raw,encoded(bad_report)))))
bad_rows=copy.deepcopy(rows);bad_rows[-1]['size_in_bytes']=len(bad_zip);bad_rows[-1]['digest']='sha256:'+r.sha(bad_zip)
bad_metadata=OUT/'wrong-offset-metadata.json';bad_metadata.write_bytes(encoded(dict(artifacts=bad_rows)))
rejected('wrong-ordered-part-offset-with-self-consistent-receipt',lambda:r.inspect_inputs(bad_metadata,bad_receipt,OUT,transport),'one complete contiguous raw interval')
assert len(controls)==4
assert r.inspect_inputs(metadata,receipt,OUT,transport)['original_manifest']==inputs['original_manifest']
report=dict(status='PASS_COMPLETE_ORIGINAL_TRANSPORT_SMALL_FIXTURE_AND_FOUR_CORRUPTION_REFUSALS',
 schema='heptatorch.common2764.transport-small-fixture.v1',
 original_reader=proof,actual_fixture_parts=len(parts),actual_fixture_archive=archive_id,
 full_PAX_entries=4,full_files=2,original_bytes=1024,controls=controls,
 every_original_transport_body_unchanged=True,only_output_budget_changed=True,
 official_current_run_artifacts_downloaded=False,current_run_qualification_granted=False,
 native_executed=False,Torch_executed=False)
(OUT/'report.json').write_bytes(encoded(report))
print(json.dumps(report,sort_keys=True))
