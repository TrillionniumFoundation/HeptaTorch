"""Restore and independently verify complete public source-analysis materials."""
import argparse,base64,hashlib,json,lzma,os,tarfile
from pathlib import Path,PurePosixPath
import verify
if not __debug__:raise RuntimeError('assertion-enabled restoration required')
def identity(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def combine(base,rows,expected):
 parts=[];offset=0
 for row in rows:
  path=PurePosixPath(row['path']);assert not path.is_absolute() and '..' not in path.parts
  text=(base/row['path']).read_bytes();assert identity(text)==row['base64']
  raw=base64.b64decode(text,validate=True);assert identity(raw)==row['raw'] and row['offset']==offset
  parts.append(raw);offset+=len(raw)
 result=b''.join(parts);assert identity(result)==expected;return result
def inputs(archive,manifest,destination):
 rows={r['path']:r for r in manifest['members']};assert len(rows)==len(manifest['members'])==35
 seen=set();total=0
 with tarfile.open(archive,'r|xz') as stream:
  for member in stream:
   assert member.isfile() and member.name in rows and member.name not in seen
   name=PurePosixPath(member.name);assert not name.is_absolute() and '..' not in name.parts and name.as_posix()==member.name
   row=rows[member.name];assert member.mode==row['mode'] and member.size==row['bytes']
   source=stream.extractfile(member);assert source is not None
   with source:raw=source.read()
   assert identity(raw)=={k:row[k] for k in ('bytes','sha256')}
   if destination is not None:
    target=destination/member.name;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb') as f:f.write(raw)
    os.chmod(target,row['mode'])
   seen.add(member.name);total+=len(raw)
 assert seen==set(rows)
 expanded=0
 with lzma.open(archive,'rb') as f:
  while chunk:=f.read(1024*1024):expanded+=len(chunk)
 assert expanded==manifest['tar_bytes']
 return {'members':len(seen),'original_bytes':total,'complete_xz_footer_read':True,'all_source_and_inventory_bytes_matched':True,'all_archive_modes_matched':True,'historical_physical_identity_transferred':False}
def main():
 parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);parser.add_argument('--verify-only',action='store_true');a=parser.parse_args()
 base=Path(__file__).resolve().parent;publication=json.loads((base/'publication-manifest.json').read_bytes())
 for row in publication['files']:
  path=PurePosixPath(row['path']);assert not path.is_absolute() and '..' not in path.parts
  raw=(base/row['path']).read_bytes();assert identity(raw)=={k:row[k] for k in ('bytes','sha256')}
 payload=json.loads((base/'payload-manifest.json').read_bytes());basis=json.loads((base/payload['input_manifest']).read_bytes())
 a.output.mkdir(parents=True,exist_ok=False)
 analysis_archive=a.output/'complete-analysis.tar.xz';analysis_archive.write_bytes(combine(base,payload['analysis_parts'],payload['analysis_archive']))
 input_archive=a.output/'complete-source-inputs.tar.xz';input_archive.write_bytes(combine(base,basis['parts'],basis['archive']))
 analysis=verify.verify(analysis_archive,base/payload['analysis_original_manifest'])
 source_inputs=inputs(input_archive,basis,None if a.verify_only else a.output)
 report={'schema':'heptatorch.generator131.source-entry-exclusion.public-restoration.v1','status':'PASS_COMPLETE_PUBLIC_SOURCE_AND_ACTUAL_ANALYSIS_ARCHIVES','publication_files_verified':len(publication['files']),'analysis':analysis,'source_inputs':source_inputs,'classification_pending':True,'general_classifier_complete':False,'whole35_qualified':False,'full_pytorch_rewrite_complete':False,'native_or_Torch_executed':False}
 text=json.dumps(report,sort_keys=True,indent=2)+'\n';(a.output/'restore-report.json').write_text(text);print(text,end='')
if __name__=='__main__':main()
