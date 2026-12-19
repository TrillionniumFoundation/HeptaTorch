"""Restore all Tensor21 originals and reconstruct every native session."""
import argparse,base64,hashlib,importlib.util,io,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 idx_raw=(a.input/'index.json').read_bytes();need(pin(idx_raw)==dict(bytes=87019,sha256='5173a217bf733d1c1436055cc55c03f45ae31fadebeabe3824adaa9f0b074d5b'),'whole original index');idx=json.loads(idx_raw)
 packed=base64.b64decode((a.input/'archive-part-0000.b64').read_text().strip(),validate=True)
 need(pin(packed)==idx['archive']==dict(bytes=49168,sha256='525a37ea486d78c02c26f7fa6171c7b85e22a2728b08ae6d10770a217d63dd91'),'whole archive')
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(packed);need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64 and pin(raw)==idx['tar'],'whole XZ CRC64/EOF and tar')
 need(idx['original_files']==len(idx['files'])==178 and idx['original_bytes']==1431906,'complete original population');rows={r['path']:r for r in idx['files']};need(len(rows)==178,'unique original names')
 a.output.mkdir(exist_ok=False);out=a.output/'originals';out.mkdir()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as f:
  members=f.getmembers();need(len(members)==178 and{m.name for m in members}==set(rows),'whole member population')
  for m in members:
   r=rows[m.name];rel=PurePosixPath(m.name);need(m.isfile()and not m.issym()and not m.islnk()and not rel.is_absolute()and '..'not in rel.parts and m.mode==r['mode']==420 and m.size==r['bytes'],'ordinary original member')
   ident=r['physical_identity'];need(len(ident)==9 and all(type(v)is int for v in ident)and stat.S_ISREG(ident[2])and stat.S_IMODE(ident[2])==420 and ident[3]==1 and ident[6]==r['bytes'],'whole original integer physical identity')
   b=f.extractfile(m).read();need(pin(b)=={k:r[k]for k in('bytes','sha256')},'entire original bytes');p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb')as target:target.write(b)
   p.chmod(420)
 reader=a.input/'basis-wire-reader.py';need(pin(reader.read_bytes())==dict(bytes=7913,sha256='3e21a35710a56278f0f94fa265b79972df8d73280cad01d3e90a8a38b63e4839'),'entire independently exercised wire reader')
 spec=importlib.util.spec_from_file_location('tensor21_original_wire_reader',reader);V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
 native=dict(bytes=13398016,sha256='918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f');checked=[]
 for path in sorted(out.rglob('transport.json')):
  t=json.loads(path.read_bytes());d=path.parent
  need(t['process_stopped']and t['clean_eof']and t['exit_code']==0 and not t['cleanup_errors']and not t['automatic_request_retry']and t['error']is None and t['binary_before']==t['binary_after']==native,'complete clean original process')
  for name in('frames.jsonl','requests.frames.bin','responses.frames.bin'):need(pin((d/name).read_bytes())==t[name],'whole original stream')
  need((d/'stderr.bin').read_bytes()==(d/'stdout-after-responses.bin').read_bytes()==b'','complete empty terminal streams')
  checked.append(dict(path=d.relative_to(out).as_posix(),**V.wire(d,t)))
 need(len(checked)==23 and sum(r['frames']for r in checked)==359,'all actual native processes and frames')
 actual_raw=(out/'actual/report.json').read_bytes();need(pin(actual_raw)==idx['full_actual']==dict(bytes=5268,sha256='d38ef8dee66ca5f693d24a0319ea6cc8ccfc0de662069b3360f1522f94cf13fd'),'whole original21 observation');actual=json.loads(actual_raw)
 need(actual['status']=='PASS'and actual['passed']==actual['total']==len(actual['cases'])==21 and actual['native']==native,'all original21 cases')
 for case in actual['cases']:
  t=(out/'actual'/case['case']/'transport.json').read_bytes();need(case['status']=='PASS'and pin(t)==case['transport']and json.loads(t)['completed_frames']==case['frames'],'every whole original case terminal')
 payload=json.loads((out/'source-payload.json').read_bytes());need(len(payload['files'])==6,'complete six-source transport')
 for row in payload['files']:
  rel=PurePosixPath(row['path']);need(not rel.is_absolute()and '..'not in rel.parts,'ordinary source path');b=(out/'repository'/rel).read_bytes()
  need(b==row['content'].encode()and pin(b)=={k:row[k]for k in('bytes','sha256')}and hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()==row['git_blob'],'every original complete Git source')
 example=json.loads((out/'example-control/runner.stdout').read_bytes());need(example==dict(loss=13.0,gradient=[4.0,6.0],after_sgd=[1.5,2.25],native_object_audit=True),'whole unchanged example expectation')
 for r in idx['files']:
  p=out/r['path'];need(pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')}and stat.S_IMODE(p.stat().st_mode)==420,'every restored original reread')
 result=dict(status='PASS_COMPLETE178_TENSOR_ORIGINALS_AND_ALL359_NATIVE_FRAMES',files=178,bytes=1431906,archive=pin(packed),index=pin(idx_raw),actual=pin(actual_raw),cases=21,native_processes=23,frames=359,complete_protocol_reconstruction=checked,source_files=6,whole_original_modes_and_integer_metadata_preserved=True,native_executed=False,Torch_executed=False,new_numerical_qualification=False)
 (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='complete_protocol_reconstruction'},sort_keys=True))
if __name__=='__main__':main()
