"""Reinspect all recorded objects using the byte-unchanged stack inspector."""
import argparse, hashlib, importlib.util, json, os, sys
from pathlib import Path

def pin(b): return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def physical(p):
    s=p.lstat();assert p.is_file() and not p.is_symlink() and s.st_nlink==1
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for key in ('materialized','native','output'):ap.add_argument('--'+key,type=Path,required=True)
    a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True,exist_ok=False);ledger={}
    def read(p):
        q=p.resolve(strict=True);before=physical(q);b=q.read_bytes();assert physical(q)==before
        row={**pin(b),'physical':before};assert str(q) not in ledger or ledger[str(q)]==row;ledger[str(q)]=row;return b
    source=a.materialized/'candidate/tools/current_runtime/source'
    inspector=a.materialized/'candidate/tools/stack_budget/inspect_stack.py'
    assert pin(read(inspector))['sha256']=='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
    spec=importlib.util.spec_from_file_location('fixed_stack_inspector',inspector)
    I=importlib.util.module_from_spec(spec);spec.loader.exec_module(I)
    build=json.loads(read(a.native/'build.json'));manifest=json.loads(read(source/'manifest.json'))
    assert build['source_sha256']=='6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066'
    assert build['native_sha256']=='791dffd64233d11c43c6386660cc9a52d504913a2bed4bdce8ad02c305522545'
    assert len(manifest['units'])==len(build['units'])==31
    views=[]
    for entry,unit in zip(manifest['units'],build['units']):
        assert entry['name']==unit['name'];raw=read(source/entry['path']);obj=read(a.native/(unit['name']+'.o'))
        assert pin(raw)['sha256']==entry['sha256']==unit['source_sha256']
        assert pin(obj)=={'bytes':unit['object_bytes'],'sha256':unit['object_sha256']}
        views.append(I.inspect(raw,obj))
    budget=I.longest(views);summary={k:v for k,v in budget.items() if k!='per_function_path_bytes'}
    assert summary==build['stack'] and summary['maximum_path_bytes']<=build['limits']['stack_path_bytes']
    for p,row in ledger.items():
        q=Path(p);assert physical(q)==row['physical'] and pin(q.read_bytes())=={k:row[k] for k in ('bytes','sha256')}
    report={'status':'PASS_ALL_31_OBJECT_STACK_REINSPECTION','objects':31,'stack':summary,'inputs':ledger,
            'all_inputs_physically_unchanged':True,'new_compiler_execution':False,'new_native_execution':False}
    with (a.output/'report.json').open('x') as f:json.dump(report,f,sort_keys=True,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    print(json.dumps({k:v for k,v in report.items() if k!='inputs'}))
if __name__=='__main__':main()
