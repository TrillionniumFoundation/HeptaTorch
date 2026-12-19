#!/usr/bin/env python3
"""Frozen reduction Storage8 sources, complete source gate, then one original-lock Torch reference."""
import hashlib,importlib.util,json,os,pathlib,stat,sys,traceback,urllib.request
CFG=json.loads("{\"ref\":\"c2cd98285824f9a1d328b5aa4da0a57e287b3530\",\"repo\":\"TrillionniumFoundation/HeptaTorch\",\"namespace\":\"tests/public_tensor_storage_reduction8_v1/reference-source-v1\",\"root\":\"/tmp/HeptaTorch-public-storage-reduction8-reference-H-v1\",\"environment\":\"/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json\",\"environment_pin\":{\"bytes\":1837,\"sha256\":\"b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241\"},\"supervisor\":\"/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py\",\"supervisor_pin\":{\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"},\"files\":{\"README.md\":{\"bytes\":1257,\"sha256\":\"f065b06b5961c1273a78a6efbd9d99a15e30a16ad7271b0ecc286763c4a11d22\"},\"cases.json\":{\"bytes\":3860,\"sha256\":\"4cefcb567e228ca76360d0d415807646896e978ea9811066e8280392300772b5\"},\"check_source-inverse.json\":{\"bytes\":3947,\"sha256\":\"d851be8dd1d32d1e14c4a015cd1d98204fc941195507e7dc5cc9c19bf427fbec\"},\"check_source.py\":{\"bytes\":6562,\"sha256\":\"f049b045cba98697b6043aece68b71743e67ed829b03c5c9b995d2150dd1e581\"},\"collect-inverse.json\":{\"bytes\":1278,\"sha256\":\"fdeb075aba4aba0012ea796f919f35b845b485672608eab10edfcb838c202c24\"},\"collect.py\":{\"bytes\":4891,\"sha256\":\"c63337cfee5f59ae1863f1473de2e95911a3a549400ca9897d42dcc77834025b\"},\"driver-inverse.json\":{\"bytes\":1705,\"sha256\":\"32bdc5512a4013c93dacf5c33b7875184044840c9f32ef5f9d604fcf2a08af1b\"},\"driver.py\":{\"bytes\":2080,\"sha256\":\"fec3f6e4fea254fba506b1623ecf6d987b35708ced0e78b0b05c2414078fd4cd\"},\"environment-identity.json\":{\"bytes\":1837,\"sha256\":\"b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241\"},\"generation3-binding.json\":{\"bytes\":2501,\"sha256\":\"949f1e2ca543f4070765382088d56c1f2e7f7a306d7f72589d4e30d20d65b35b\"},\"leaf-README.md\":{\"bytes\":1810,\"sha256\":\"02f51c1af309ba9b697773004bd1bf91ffc0eb88eb9a621e2097a47da7dfbe61\"},\"leaf-basis-check_source.py\":{\"bytes\":4901,\"sha256\":\"24e718e37403c7b378fccefdfae69abe46a1be9d11c29d2f74b8752bb25e7ee1\"},\"leaf-basis-collect.py\":{\"bytes\":5086,\"sha256\":\"5e926ed82a6574ff3becabc77b580d22a70fe53af5ed3712f0cdb537a9a529a9\"},\"leaf-basis-run.py\":{\"bytes\":8444,\"sha256\":\"645df0039ed760fdb8c7d82348509473c4373c8a665155e6d8d04b6537c43f52\"},\"leaf-cases.json\":{\"bytes\":6091,\"sha256\":\"c40e5a67fa3536b39e8ffc8624c0afb93d07a8cae0a70eec45662df820aa6026\"},\"leaf-check_source-inverse.json\":{\"bytes\":1290,\"sha256\":\"d7b440adc0d6395120d81a9004c2be2eb45f9bcb6c83bd43e9fa2bdbcf93fe5d\"},\"leaf-check_source.py\":{\"bytes\":5481,\"sha256\":\"3675593bb40e64bc08d3c0b5fe5474c67b668923d5300623cc4884b89c5d9578\"},\"leaf-collect-inverse.json\":{\"bytes\":5262,\"sha256\":\"be817f91476a9bf44d3be642fd85a497ad8ef30f600ab860ed473170d8c8765f\"},\"leaf-collect.py\":{\"bytes\":4898,\"sha256\":\"f5e545a40e8e3701799f8ef4415bec46ba4c29e6219ffce8ccfc24a7bf3c25ab\"},\"leaf-driver.py\":{\"bytes\":1985,\"sha256\":\"f3643acea44bb03da647e1f56bd73a25d89bf458e70c6848f3e93f25c6a0e62b\"},\"leaf-environment-identity.json\":{\"bytes\":1837,\"sha256\":\"b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241\"},\"leaf-generation3-binding.json\":{\"bytes\":2501,\"sha256\":\"949f1e2ca543f4070765382088d56c1f2e7f7a306d7f72589d4e30d20d65b35b\"},\"leaf-observer.py\":{\"bytes\":6809,\"sha256\":\"c180410d44809098c83f6cc2aabe368675092b0d355839e644a4a54f65c1bbf7\"},\"leaf-run-inverse.json\":{\"bytes\":7527,\"sha256\":\"8522d85d98f630fa4b05670bcaf487d1ad77adbabd4ed27f121dc0e39285cc47\"},\"leaf-run.py\":{\"bytes\":9041,\"sha256\":\"e26f97baea368526af48d99c5451526cf5da6f6416e74a173a00c5b33411a854\"},\"leaf-source-index.json\":{\"bytes\":2139,\"sha256\":\"b9ce49a6b9b80801b7d64e7a5b19998daedf6c87b4408311b1f63b1f3b5efd62\"},\"observer.py\":{\"bytes\":6809,\"sha256\":\"c180410d44809098c83f6cc2aabe368675092b0d355839e644a4a54f65c1bbf7\"},\"run-inverse.json\":{\"bytes\":1545,\"sha256\":\"17554e77923b1d626d7129178feccd8d899b69b9f337d59addf5aa2178cd96c8\"},\"run.py\":{\"bytes\":9027,\"sha256\":\"929e243b90707481a16432d66b2719812c523ca8851c403fa6f50696c7a9dc81\"},\"source-index.json\":{\"bytes\":4118,\"sha256\":\"28cf56e8557089e832ddbe080449c5a1b1f060156f56061c24bd2c1ddb1db422\"}}}")
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path,wanted=None):
    path=pathlib.Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary whole input")
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in
        ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole input identity")
    if wanted is not None:need(pin(raw)==wanted,"whole pinned input")
    return raw
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    path.chmod(0o644);need(read(path)==raw,"whole create/readback")
def save(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(path,label):
    spec=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source supervisor")
    os.umask(0o022)
    root=pathlib.Path(CFG["root"]);root.mkdir(parents=True,exist_ok=False);package=root/"package";package.mkdir()
    report={"schema":"heptatorch.public-storage-reduction8.reference-stage.v1","status":"FAIL_SOURCE_STAGE","Torch_started":False,"native_executed":False,"Owner_capture_executed":False}
    try:
        for name,wanted in CFG["files"].items():
            need(pathlib.Path(name).name==name and name not in (".",".."),"one-level frozen source name")
            url="https://raw.githubusercontent.com/"+CFG["repo"]+"/"+CFG["ref"]+"/"+CFG["namespace"]+"/"+name
            with urllib.request.urlopen(url,timeout=60) as h:raw=h.read(wanted["bytes"]+1)
            need(pin(raw)==wanted,"complete immutable reference source");write(package/name,raw)
        need({p.name for p in package.iterdir()}==set(CFG["files"]) and len(CFG["files"])==30,"closed full30 source package")
        for name,wanted in CFG["files"].items():
            raw=read(package/name,wanted)
            need(stat.S_IMODE((package/name).stat().st_mode)==0o644,"original source mode")
            if name.endswith(".py"):compile(raw,str(package/name),"exec")
        need(read(CFG["environment"],CFG["environment_pin"])==read(package/"environment-identity.json"),"exact current generation3 identity")
        read(CFG["supervisor"],CFG["supervisor_pin"]);P=module(CFG["supervisor"],"storage_reduction_original_supervisor")
        argv=[sys.executable,"-I","-S","-B",str(package/"check_source.py"),"--output",str(root/"source-check"/"report.json")]
        directory=root/"source-check"/"process";directory.mkdir(parents=True,exist_ok=False)
        intent={"argv":argv,"cwd":str(root),"timeout_seconds":1200};save(directory/"request.json",intent)
        terminal=P.execute(argv,directory,1200,cwd=root,mirror_stderr=True);save(directory/"terminal.json",terminal)
        for name in ("stdout","stderr"):
            need(pin(read(directory/("runner."+name)))=={"bytes":terminal[name+"_bytes"],"sha256":terminal[name+"_sha256"]},"whole source phase stream")
        need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete original source phase")
        actual=json.loads(read(root/"source-check"/"report.json"))
        need(actual["status"]=="PASS_COMPLETE_MSE_STORAGE8_SOURCE_ONLY" and actual["source_count"]==30 and actual["cases"]==8 and actual["snapshots"]==24 and len(actual["inverses"])==4 and len(actual["inherited_original_inverses"])==3 and len(actual["negative_controls"])==5 and len(actual["cli"])==2,"all original source predicates")
        for name,wanted in CFG["files"].items():read(package/name,wanted)
        command=[sys.executable,"-I","-S","-B",str(package/"run.py"),"--environment",CFG["environment"],"--environment-sha256",CFG["environment_pin"]["sha256"],"--source-manifest-sha256",CFG["files"]["source-index.json"]["sha256"],"--output",str(root/"reference")]
        report.update(status="PASS_SOURCE_READY_FOR_ONE_REFERENCE",source_check=pin(read(root/"source-check"/"report.json")),source_terminal=terminal,reference_argv=command,environment=CFG["environment_pin"],package=CFG["files"],original_worker_timeout=1200,outer_timeout=1800,reference_population={"cases":8,"snapshots":24},prior_reference_reused=False)
        save(root/"stage.json",report)
        os.execv(sys.executable,command)
    except BaseException:
        report["error"]=traceback.format_exc();save(root/"stage-failure.json",report);print(json.dumps(report),flush=True);return 1
if __name__=="__main__":raise SystemExit(main())
