import argparse,gzip,hashlib,json,os,stat,sys
from pathlib import Path
def pin(raw): return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path,expected=None):
    p=Path(path)
    a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
    raw=p.read_bytes()
    b=p.lstat()
    fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode","st_nlink")
    assert all(getattr(a,k)==getattr(b,k) for k in fields) and len(raw)==b.st_size
    actual=pin(raw)
    if expected is not None: assert actual==expected,(str(path),actual,expected)
    return raw,actual,{k:getattr(b,k) for k in fields}
def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    p=argparse.ArgumentParser()
    p.add_argument("--config",required=True)
    a=p.parse_args()
    config_bytes,config_pin,_=read(a.config)
    config=json.loads(config_bytes)
    assert config["schema"]=="heptatorch.retained96.two-pinned-report-copy.r151.v1"
    assert len(config["reports"])==2
    output=Path(config["output"])
    assert not output.exists()
    assert os.statvfs(output.parent).f_bavail*os.statvfs(output.parent).f_frsize>=1073741824
    output.mkdir()
    copied=[]
    for row in config["reports"]:
        raw,original,identity=read(row["path"],row["pin"])
        compressed=gzip.compress(raw,compresslevel=6,mtime=0)
        assert gzip.decompress(compressed)==raw
        path=output/(row["name"]+".json.gz")
        with path.open("xb") as f: f.write(compressed)
        back,stored,_=read(path,pin(compressed))
        assert gzip.decompress(back)==raw
        reread,unchanged,after=read(row["path"],original)
        assert reread==raw and identity==after
        copied.append({"original_path":row["path"],"original":original,
                       "original_identity":identity,"gzip_path":str(path),"gzip":stored,
                       "complete_original_reread_unchanged":True,
                       "complete_decompression_byte_equality":True})
    result={"schema":"heptatorch.retained96.two-pinned-report-copy-result.r151.v1",
            "status":"PASS_TWO_COMPLETE_PINNED_REPORT_LOSSLESS_COPIES","config":config_pin,
            "reports":copied,"original_unknown_archive_job":"1a2880a5a00-774e-4903",
            "original_unknown_job_restarted_or_changed":False,
            "native_executed_here":False,"Torch_executed_here":False,
            "numeric_observers_executed_here":False,"full_raw_directory_archive_claimed":False}
    with (output/"report.json").open("x") as f:
        json.dump(result,f,sort_keys=True,indent=2)
        f.write("\n")
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
