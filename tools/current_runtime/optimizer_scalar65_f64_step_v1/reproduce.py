#!/usr/bin/env python3
"""Restore the complete HIA source, rederive it, and reproduce both native builds."""
import argparse,hashlib,importlib.util,json,lzma,shutil,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 lock=json.loads((HERE/'source-lock.json').read_text())
 for row in lock['files']:
  p=HERE/row['path'];assert p.resolve().is_relative_to(HERE) and not p.is_symlink()
  assert pin(p.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 def run(args):
  p=subprocess.run([sys.executable,'-I','-S','-B',*map(str,args)],env={'PATH':''},timeout=1200)
  assert p.returncode==0,args
 index=json.loads((HERE/'recovery/selected-base-parts.json').read_text());raw=b''
 for row in index['parts']:
  b=(HERE/row['path']).read_bytes();assert pin(b)=={k:row[k] for k in ('bytes','sha256')};raw+=b
 assert pin(raw)==index['archive'];(out/'selected-base.tar.xz').write_bytes(raw)
 run([HERE/'unpack_archive.py','--archive',out/'selected-base.tar.xz','--output',out/'restored-base'])
 spec=importlib.util.spec_from_file_location('storage_recovery_graft',HERE/'storage-package/graft.py')
 G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
 sources=G.package(HERE/'storage-package');parent=(out/'restored-base/source-v3/aggregate.hepta').read_bytes()
 candidate,proof=G.apply(parent,sources);(out/'source3759').mkdir();(out/'source3759/aggregate.hepta').write_bytes(candidate)
 (out/'source3759/reconstruction.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
 run([HERE/'derive.py','--parent',out/'source3759/aggregate.hepta','--math-source',HERE/'inputs/pow192.hepta','--math-generator',HERE/'inputs/pow192-generate.py','--checkers',out/'restored-base/package/checkers','--output',out/'source3786'])
 expected=lzma.decompress((HERE/'source/aggregate.hepta.xz').read_bytes())
 assert pin(expected)==dict(bytes=12243123,sha256='6b017e067262d460fd415c6475ba78f9ee10a88cfcbc3155277f2595001c3887')
 assert (out/'source3786/aggregate.hepta').read_bytes()==expected
 shutil.copyfile(HERE/'build.py',out/'build.py');run([out/'build.py'])
 print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_REDERIVATION_AND_PAIRED_NATIVE_BUILD',numeric_qualification=False,full_pytorch_rewrite_complete=False)))
if __name__=='__main__':main()
