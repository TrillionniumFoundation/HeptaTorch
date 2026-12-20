"""Source-only whole linked writer inventory with complete input custody."""
from pathlib import Path
import argparse, gzip, hashlib, importlib.util, json, sys, time, traceback


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    p=argparse.ArgumentParser()
    for key in ('artifact','source','output'):
        p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    a.output.mkdir(parents=True,exist_ok=False)
    inputs={}
    def read(path):
        path=Path(path).absolute();before=path.stat();raw=path.read_bytes();after=path.stat()
        assert (before.st_dev,before.st_ino,before.st_size,before.st_mode,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mode,after.st_mtime_ns,after.st_ctime_ns)
        identity=dict(**pin(raw),mode=after.st_mode&511)
        assert str(path)not in inputs or inputs[str(path)]==identity
        inputs[str(path)]=identity
        return raw
    def load(path,name):
        raw=read(path);spec=importlib.util.spec_from_file_location(name,path)
        module=importlib.util.module_from_spec(spec);sys.modules[name]=module
        exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
        return module
    def emit(name,value):
        raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode();data=gzip.compress(raw,mtime=0)
        (a.output/(name+'.json.gz')).write_bytes(data)
        assert gzip.decompress(data)==raw
        return dict(path=name+'.json.gz',compressed=pin(data),original=pin(raw))
    started=time.monotonic();status='FAILED';artifacts={};read(Path(__file__))
    try:
        P=load(a.source/'ssa_paths.py','writer_ssa_parser')
        I=load(a.source/'typed_inventory.py','writer_typed_inventory')
        W=load(a.source/'census.py','writer_census')
        raw=read(a.artifact/'manifest.json')
        assert hashlib.sha256(raw).hexdigest()=='4883fdc2533aed20be59469e994df3fa772f1aceaab243fa073f5dc2069e71d1'
        manifest=json.loads(raw)
        units={row['path'].split('/',1)[1]:read(a.artifact/row['path'])for row in manifest['units']}
        result=W.collect(P,I,units,raw)
        s=result['summary']
        assert(s['primitive_write_sites'],s['direct_primitive_writer_functions'],s['calls_to_primitive_writer_functions'])==(65,40,3151)
        for name,value in result.items():
            artifacts[name]=emit(name,value)
        status=s['status']
    except BaseException as error:
        (a.output/'failure.json').write_text(json.dumps(dict(error=repr(error),traceback=traceback.format_exc()),sort_keys=True,indent=2)+'\n')
        traceback.print_exc()
    for path in list(inputs):read(path)
    report=dict(status=status,artifacts=artifacts,inputs=inputs,inputs_unchanged=True,
                elapsed_seconds=time.monotonic()-started,source33_qualified=False,native_executed=False)
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items()if k!='inputs'},sort_keys=True),flush=True)
    assert status!='FAILED','complete failed inventory preserved'


if __name__=='__main__':main()
