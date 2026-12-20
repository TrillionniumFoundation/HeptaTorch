"""Independently reread both cold builds, native products and full link inputs."""
from pathlib import Path
import argparse, hashlib, json, stat, struct
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stamp(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--first',required=True,type=Path);p.add_argument('--second',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    inputs={};reports=[]
    def read(path,want=None):
        before=path.lstat();assert stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1
        raw=path.read_bytes();assert stamp(before)==stamp(path.lstat())
        if want is not None:assert pin(raw)=={k:want[k]for k in('bytes','sha256')}
        inputs[str(path)]=dict(**pin(raw),mode=stat.S_IMODE(before.st_mode),physical=stamp(before));return raw
    for root in (a.first,a.second):
        report=json.loads(read(root/'report.json'))
        assert report['status']=='PASS_NATIVE_COLD_BUILD_ONLY'and report['units']==31 and report['tool_processes']==32
        assert not report['object_reuse']and report['all_inputs_unchanged']and report['elapsed_seconds']<=1200
        for path,wanted in report['inputs'].items():
            read(Path(path),wanted);assert inputs[path]['physical']==wanted['physical']
        manifest=json.loads(read(root/'manifest.json'));objects=[]
        assert len(manifest['units'])==31
        for entry,record in zip(manifest['units'],report['processes'][:-1]):
            assert entry['name']==record['name']
            raw=read(Path(record['input_path']),record['input'])
            assert pin(raw)['sha256']==entry['sha256']
            obj=read(root/'objects'/(entry['name']+'.o'),record['stdout']);objects.append(obj)
            assert record['exit_code']==0 and not record['timed_out']and record['stdout_eof']and record['stderr_eof']and record['process_stopped']
            assert not read(root/'processes'/entry['name']/'stderr',record['stderr'])
        link=b'HIACGS01'+struct.pack('<3Q',31,4,0)+b'step'+b''.join(struct.pack('<Q',len(b))+b for b in objects)
        assert read(root/'link.request.bin',report['processes'][-1]['input'])==link
        last=report['processes'][-1];assert last['name']=='heptatorch'and last['exit_code']==0 and not last['timed_out']
        assert last['stdout_eof']and last['stderr_eof']and last['process_stopped']
        assert not read(root/'processes/heptatorch/stderr',last['stderr'])
        image=read(root/'heptatorch',last['stdout']);assert pin(image)==report['native']
        reports.append(report)
    assert reports[0]['source']==reports[1]['source']and reports[0]['full_source']==reports[1]['full_source']
    assert reports[0]['limits']==reports[1]['limits']and reports[0]['stack']==reports[1]['stack']
    products=[]
    paths=['objects/'+r['name']+'.o'for r in reports[0]['processes'][:-1]]+['heptatorch','toolchain/stack-module-compiler','toolchain/stack-linker-session']
    for relative in paths:
        first=read(a.first/relative);second=read(a.second/relative)
        assert first==second and inputs[str(a.first/relative)]['mode']==inputs[str(a.second/relative)]['mode']
        products.append(dict(path=relative,**pin(first),mode=inputs[str(a.first/relative)]['mode']))
    report=dict(schema='heptatorch.scan3940.native-pair-readback.v1',status='PASS_IDENTICAL_NATIVE_COLD_PAIR',
                source=reports[0]['source'],full_source=reports[0]['full_source'],native=reports[0]['native'],
                units_per_build=31,tool_processes=64,compared_native_products=34,products=products,
                complete_link_requests_reconstructed=2,limits=reports[0]['limits'],stack=reports[0]['stack'],
                inputs=inputs,native_or_Torch_executed_by_reader=False,old_physical_qualification_transferred=False,
                public_entry_qualified=False,full_pytorch_rewrite_complete=False)
    with a.output.open('x')as out:json.dump(report,out,sort_keys=True,indent=2);out.write('\n')
    print(json.dumps({k:v for k,v in report.items()if k not in('products','inputs')},sort_keys=True))
if __name__=='__main__':main()
