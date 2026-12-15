#!/usr/bin/env python3
"""Read the original source-only package and execute its unchanged finite source checker."""
import hashlib,json,os,stat,subprocess,sys
from pathlib import Path,PurePosixPath
C=json.loads("{\"root\":\"/workspace/scratch/96be4b2d4f31/runtime_main2352_native20_v1/independent-assembly-v1\",\"index\":\"/workspace/scratch/96be4b2d4f31/runtime_main2352_native20_v1/delivery-v1/complete-source-carriers/index.json\",\"index_pin\":{\"bytes\":88429,\"git_blob_sha1\":\"10a8fe4bc9d00af38d26f538137869fc14902bc5\",\"sha256\":\"f92da070e0b857b45f8e35f78ea905b21f6ca6fb99ea2b2d378dfb2571bdbdd7\"},\"checker_pin\":{\"bytes\":20575,\"git_blob_sha1\":\"e0c8d8b44699bc8c0b877a9e784031814549be78\",\"sha256\":\"0db767dd1d493e0c440a4c5ed4f8139ea15d40832022e0a19db653f830bee41b\"},\"output\":\"/tmp/root2352_native20_review_v905\"}")
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def signature(s):
 return(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def whole(path,expected):
 path=Path(path);a=path.lstat()
 assert path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,str(path)
 with path.open('rb')as f:
  assert signature(os.fstat(f.fileno()))==signature(a)
  b=f.read();assert signature(os.fstat(f.fileno()))==signature(a)
 assert signature(path.lstat())==signature(a)and pin(b)==expected,str(path)
 return b,dict(pin=pin(b),mode=stat.S_IMODE(a.st_mode),physical=signature(a))
def save(p,j):
 b=(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with p.open('xb')as f:f.write(b)
 return pin(b)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert sys.version_info[:2]==(3,12)
 root=Path(C['root']);out=Path(C['output']);assert not out.exists();out.mkdir()
 index_raw,index_record=whole(C['index'],C['index_pin']);index=json.loads(index_raw)
 assert index['file_count']==268 and index['file_payload_bytes']==61571718
 initial={};total=0
 for name,row in sorted(index['files'].items()):
  n=PurePosixPath(name);assert not n.is_absolute()and'..'not in n.parts and str(n)==name
  raw,record=whole(root/name,row['pin']);assert record['mode']==row['mode']
  initial[name]=record;total+=len(raw)
 assert len(initial)==268 and total==61571718
 checker=whole(root/'check_integration.py',C['checker_pin'])[0]
 argv=[sys.executable,'-I','-S','-B',str(root/'check_integration.py'),'--root',str(root),
       '--generated',str(root/'generated-v1'),'--repository',str(root/'repository'),'--output',str(out/'static')]
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180,check=False)
 (out/'checker.stdout').write_bytes(p.stdout);(out/'checker.stderr').write_bytes(p.stderr)
 process=dict(argv=argv,exit_code=p.returncode,stdout=pin(p.stdout),stderr=pin(p.stderr),
              stdout_utf8=p.stdout.decode(),stderr_utf8=p.stderr.decode(),
              stdout_EOF=True,stderr_EOF=True,original_checker_changed=False,
              compiler_executed=False,native_executed=False,Torch_executed=False)
 save(out/'process.json',process)
 assert p.returncode==0 and p.stderr==b'',process
 result_raw=(out/'static/result.json').read_bytes();result=json.loads(result_raw)
 assert result['status']=='PASS_SOURCE_ONLY_COMPLETE_AVAILABLE_INPUTS_AND_ACTUAL_UNBOUND_DERIVATION'
 assert result['available_input_count']==81 and result['actual_python_AST_modules']==30
 assert len(result['production_files'])==11 and len(result['derived_sources'])==34
 assert len(result['workflow_shells'])==19 and len(result['exact_trigger_paths'])==83
 assert len(result['unbound_rejections'])==2 and result['unread_local_original_binary_archive']==[]
 assert result['all_original20_numeric_Owner_and620_controls_unchanged']
 assert result['all_pure_predicates_unchanged_except_returned_source_identity']
 assert result['all_strict_comparison_functions_unchanged']
 assert all(result[k]is None for k in ('actual_SOURCE','actual_cold_pair','actual_ELF','actual_native20','actual_official20','actual_integrated_comparison'))
 assert all(result[k]is False for k in ('native_executed','Torch_executed','compiler_executed'))
 for name,row in index['files'].items():assert whole(root/name,row['pin'])[1]==initial[name]
 assert whole(C['index'],C['index_pin'])==(index_raw,index_record)
 report=dict(schema='heptatorch.root2352.native20.complete-source-review.v1',
  status='PASS_COMPLETE268_SOURCE_BODIES_AND_UNMODIFIED_SOURCE_CHECKER_ONLY',
  reader=pin(Path(__file__).read_bytes()),argv=sys.argv,orig_argv=sys.orig_argv,
  original268_bodies=initial,original_body_bytes=total,index=C['index_pin'],checker=pin(checker),
  process=process,complete_new_checker_result=result,complete_new_checker_result_pin=pin(result_raw),
  whole_original_source_bytes_and_physical_metadata_unchanged=True,
  compiler_executed=False,native_executed=False,Torch_executed=False,
  original_formal2352_CI_separate=True,known_select60003_Version_failure_not_qualified_by_Saved20=True,
  derivative_complete_qualification=False,whole_native_declaration_qualified=False)
 rp=save(out/'report.json',report)
 print(json.dumps(dict(status=report['status'],report=rp,bodies=268,source_inputs=81,Python_AST=30,
                      derived=34,shells=19,exact_trigger_paths=83,actual_native20=None,actual_official20=None),sort_keys=True))
if __name__=='__main__':main()
