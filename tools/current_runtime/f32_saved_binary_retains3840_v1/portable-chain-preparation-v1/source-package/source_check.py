"""Check the complete preparer and every original78-source predicate."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,stat,sys
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def validate():
 raw=(HERE/'source-lock.json').read_bytes();rows=json.loads(raw)['files'];names={r['path']for r in rows}|{'source-lock.json'}
 need(len(names)==len(rows)+1==82 and not any(p.is_symlink()for p in HERE.rglob('*'))and {p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==names,'entire82 source closure')
 data={}
 for n in names:
  p=HERE/n;s=p.lstat();b=p.read_bytes();z=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==420 and [getattr(s,k)for k in('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')]==[getattr(z,k)for k in('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')],'stable ordinary0644 source');data[n]=b
  if n.endswith('.py'):ast.parse(b)
 for r in rows:need(pin(data[r['path']])=={k:r[k]for k in('bytes','sha256')}and r['mode']==420,'whole source pin')
 spec=importlib.util.spec_from_file_location('portable3840_preparer_checked',HERE/'prepare.py');P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 original,gate=P.template(HERE/'template');need(len(original)==78 and gate['whole_admission_edits']==19,'entire original78-source gate')
 for n,b in data.items():need((HERE/n).read_bytes()==b,'every entire source reread')
 return dict(status='PASS_PORTABLE3840_COMPLETE_PREPARER_SOURCE_ONLY',source_files=82,original_source_files=78,source_lock=pin(raw),files={n:pin(b)for n,b in sorted(data.items())},whole_original_gate=gate,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source check')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=validate();b=(json.dumps(r,sort_keys=True,indent=2)+'\n').encode();a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('xb')as f:f.write(b)
 a.output.chmod(420);need(a.output.read_bytes()==b,'whole source report');print(json.dumps(dict(status=r['status'],source_files=r['source_files'],source_lock=r['source_lock']),sort_keys=True))
if __name__=='__main__':main()
