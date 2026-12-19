"""Restore the complete126 admission originals without running native code."""
import argparse,base64,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 idx_raw=(a.input/'index.json').read_bytes();need(pin(idx_raw)==dict(bytes=68053,sha256='a7de1cf73fa35fa57c7373529cf3e65ac6e992bbec6d54cc5d7b3b027f64f9c7'),'whole original index including integer nanoseconds');idx=json.loads(idx_raw)
 need(idx['original_files']==len(idx['files'])==126 and idx['original_bytes']==13035420,'complete original file and byte populations')
 parts=sorted(a.input.glob('archive-part-*.b64'));need(len(parts)==14,'complete archive parts');packed=b''.join(base64.b64decode(p.read_text().strip(),validate=True)for p in parts)
 need(pin(packed)==idx['archive']==dict(bytes=909952,sha256='8b6d3930deaf055d4bb2a2b136a37d3671f9defd0e326187be380b28b1754f77'),'whole immutable archive')
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(packed);need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64 and pin(raw)==idx['tar'],'whole XZ CRC64/EOF and original tar')
 a.output.mkdir(exist_ok=False);out=a.output/'originals';out.mkdir();rows={r['path']:r for r in idx['files']};need(len(rows)==126,'unique original files')
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as archive:
  members=archive.getmembers();need(len(members)==len(rows)and{m.name for m in members}==set(rows),'entire archive population')
  for m in members:
   rel=PurePosixPath(m.name);r=rows[m.name];need(m.isfile()and not m.issym()and not m.islnk()and not rel.is_absolute()and '..'not in rel.parts and m.mode==r['mode']==420 and m.size==r['bytes'],'ordinary original member')
   ident=r['physical_identity'];need(len(ident)==9 and all(type(v)is int for v in ident)and ident[2]==stat.S_IFREG|420 and ident[3]==1 and ident[6]==r['bytes'],'complete original integer identity')
   data=archive.extractfile(m).read();need(pin(data)=={k:r[k]for k in('bytes','sha256')},'every entire original member');p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb')as f:f.write(data)
   p.chmod(420);need(p.read_bytes()==data and stat.S_IMODE(p.stat().st_mode)==420,'whole restored bytes and mode')
 original=(out/'actual/admission.json').read_bytes();need(pin(original)==idx['full_admission']==dict(bytes=9835129,sha256='328f2ed454426c09ee8f16868bc21fb153d293d71b12514972d2a848085b58b1'),'whole original full admission')
 j=json.loads(original);need(j['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and len(j['inputs'])==3710 and j['audit']==dict(process_attempts=0,Torch_import_attempts=0),'complete actual admission population')
 for path,row in j['inputs'].items():
  s=row['physical'];need(Path(path).is_absolute()and len(s)==7 and all(type(v)is int for v in s)and s[2]==row['bytes']and stat.S_ISREG(s[3])and stat.S_IMODE(s[3])==row['mode']and s[4]==1,'all3710 complete original integer physical identities')
 need(j['units']==31 and j['products_per_side']==66 and j['processes']==64 and j['external_call_sites']==30931 and j['original_global_patch_capacity']==32768,'all actual original counts')
 need(j['all_inputs_whole_bytes_and_identity_rechecked']and j['all_actual_modes_and_executable_bits_verified']and j['full_original_linker_frames_reconstructed']and j['whole_object_stack_recomputed'],'whole actual original physical predicates')
 for r in idx['files']:need(pin((out/r['path']).read_bytes())=={k:r[k]for k in('bytes','sha256')},'all restored originals reread')
 result=dict(status='PASS_COMPLETE126_ADMISSION_ORIGINALS_AND3710_INTEGER_IDENTITIES',archive=pin(packed),index=pin(idx_raw),full_admission=pin(original),files=126,bytes=13035420,source_files=115,original_physical_input_identities=3710,all_original_modes_preserved=True,all_original_integer_nanoseconds_preserved=True,native_executed=False,Torch_executed=False,new_qualification_granted=False)
 (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
