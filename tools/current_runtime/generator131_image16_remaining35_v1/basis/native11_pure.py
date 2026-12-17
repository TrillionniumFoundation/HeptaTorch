#!/usr/bin/env python3
"""Reexecute every original native11 assertion using complete captured bytes; no process or Torch."""
import argparse
import builtins
import hashlib
import json
from pathlib import Path
import resource
import sys
import traceback
import types

def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def no_execution(event,args):
    if event in {"subprocess.Popen","os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","pty.spawn"}:
        raise RuntimeError("independent native11 replay rejects "+event)
    if event=="import" and args and isinstance(args[0],str) and (args[0]=="torch" or args[0].startswith("torch.")):
        raise RuntimeError("independent native11 replay rejects Torch")
    if event=="open" and args and isinstance(args[0],str) and args[0].startswith("/proc/"):
        raise RuntimeError("independent native11 replay never reads live proc memory")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real assertion-enabled -I -S -B")
sys.addaudithook(no_execution)

class KernelReplay:
    def __init__(self,S,root,inputs,children):
        self.S,self.root,self.inputs,self.children=S,root,inputs,children
        self.report=json.loads(inputs.bind(root/"report.json"));self.rows=self.report["events"];self.at=0;self.sessions=0
        need(self.report["system_operations_forwarded_unchanged"] is True
             and self.report["original_qualifier_source_modified"] is False,"actual unchanged kernel calls")
        need(len(self.report["children"])==len(children)==5,"all original kernel observed children")
        for old,child in zip(self.report["children"],children):
            need(old["pid"]==child["pid"] and old["native_sha256"]==child["proc_exe_sha256"],"exact actual kernel/transport PID")
    def next(self,kind,**wanted):
        need(self.at<len(self.rows),"no extra replayed kernel observation")
        row=self.rows[self.at]
        need(row["index"]==self.at and row["kind"]==kind and all(row[key]==value for key,value in wanted.items()),
             "exact original kernel observation order and arguments")
        need(json.loads(self.inputs.bind(self.root/("event-%06d.json"%self.at)))==row,"whole captured kernel event")
        self.at+=1
        if "payload" in row:
            payload=row["payload"];raw=self.inputs.bind(self.root/payload["path"],payload["sha256"])
            need(len(raw)==payload["bytes"],"entire captured kernel bytes")
            return row,raw
        return row,None
    def session(self,base):
        kernel=self
        class Session(base):
            def __init__(self,executable,preexec_fn=None):
                i=kernel.sessions
                need(i<5 and (preexec_fn is not None)==(i==3),"original entropy-denied session position")
                if preexec_fn is not None:
                    need(preexec_fn.__name__=="entropy_denial","only original actual kernel entropy control")
                super().__init__(executable,preexec_fn=None)
                self.process.pid=kernel.children[i]["pid"]
                observed=kernel.report["children"][i]
                kernel.next("session",child_index=i,pid=self.process.pid,start_ticks=observed["start_ticks"],
                            native_sha256=kernel.S.IMAGE,real_entropy_denial=(i==3))
                kernel.sessions+=1
        return Session
    def path(self,*args):
        path=Path(*args);parts=path.parts
        if len(parts)!=4 or parts[:2]!=("/","proc"):return path
        need(parts[2].isdigit() and parts[3] in ("maps","statm"),"only original captured proc path")
        kernel=self
        class ReadPath:
            def read_text(self,*args,**kwargs):
                need(not args and not kwargs,"original complete proc text read")
                _,raw=kernel.next("proc_text",pid=int(parts[2]),leaf=parts[3])
                return raw.decode()
        return ReadPath()
    def open(self,path,mode="r",*args,**kwargs):
        parts=Path(path).parts
        if len(parts)!=4 or parts[:2]!=("/","proc"):return builtins.open(path,mode,*args,**kwargs)
        need(parts[2].isdigit() and parts[3]=="mem" and mode=="rb" and not args and kwargs=={"buffering":0},
             "original read-only memory observation")
        pid=int(parts[2]);row,_=self.next("mem_open",pid=pid);stream=row["stream"];kernel=self
        class Memory:
            def __enter__(self):return self
            def seek(self,offset):
                row,_=kernel.next("mem_seek",pid=pid,stream=stream,offset=offset);return row["result"]
            def read(self,size):
                _,raw=kernel.next("mem_read",pid=pid,stream=stream,requested=size);return raw
            def __exit__(self,kind,value,tb):
                kernel.next("mem_close",pid=pid,stream=stream,normal=(kind is None))
        return Memory()
    def sysconf(self,name):
        row,_=self.next("sysconf",name=name);return row["result"]
    def prlimit(self,pid,kind,*limits):
        row,_=self.next("prlimit",pid=pid,resource=kind,limits=json.loads(json.dumps(list(limits))))
        return tuple(row["result"])
    def install(self,program):
        program.Path=self.path;program.open=self.open
        actual_os=program.os;actual_resource=program.resource;kernel=self
        class OS:
            def __getattr__(self,name):return getattr(actual_os,name)
            sysconf=staticmethod(kernel.sysconf)
        class Resource:
            def __getattr__(self,name):return getattr(actual_resource,name)
            prlimit=staticmethod(kernel.prlimit)
        program.os=OS();program.resource=Resource()
    def complete(self):
        need(self.at==len(self.rows) and self.sessions==5,"every complete original kernel observation consumed")
        return dict(events=self.at,sessions=5,actual_proc_reads=False,actual_quota_changes=False)

class ReferenceReplay:
    def __init__(self,S,C,records,original,target,inputs):
        self.S,self.C,self.records,self.inputs=S,C,records,inputs
        self.rows=original["independent_reference_processes"];self.at=0
        self.actual_cpp=records/"native11/original/std-mt-reference"
        self.replay_cpp=target/"std-mt-reference"
        self.authorities=json.loads(inputs.bind(records/"actual-reference-authorities/report.json"))["processes"]
        need(len(self.rows)==len(self.authorities)>0,"all captured real C++ reference calls")
        self.bindings=[]
    def run(self,argv,**kwargs):
        need(self.at<len(self.rows) and type(argv) is list and kwargs.get("capture_output") is True
             and set(kwargs)<= {"capture_output","check"},"same original independent reference options")
        old=self.rows[self.at];record=self.authorities[self.at];directory=Path(record["directory"])
        receipt=self.C.process(self.S,directory,self.inputs,old["argv"])
        need(receipt==record["receipt"] and old["exit_code"]==0 and old["error"] is None,"actual original reference terminal")
        requested=[str(v) for v in argv];mapped=[str(self.actual_cpp) if value==str(self.replay_cpp) else value for value in requested]
        need(mapped==old["argv"],"whole reference argv differs only by declared replay artifact path")
        executable=Path(old["argv"][0]).resolve(strict=True);raw=self.inputs.bind(executable,old["executable"]["sha256"])
        need(len(raw)==old["executable"]["bytes"] and executable.stat().st_mode&0o7777==old["executable"]["mode"],
             "whole original reference executable bytes and mode")
        streams={}
        for stream in ("stdout","stderr"):
            body=self.inputs.bind(Path(old["directory"])/(stream+".bin"),old[stream+"_sha256"])
            actual=self.inputs.bind(directory/("runner."+stream),receipt[stream+"_sha256"])
            need(body==actual and len(body)==old[stream+"_bytes"]==receipt[stream+"_bytes"]
                 and old[stream+"_EOF"] and receipt[stream+"_EOF"],"same complete original reference streams")
            streams[stream]=body
        if self.at==0:
            need(requested[-2:]==["-o",str(self.replay_cpp)] and not self.replay_cpp.exists(),
                 "original compiler artifact creation only")
            body=self.inputs.bind(self.actual_cpp)
            self.replay_cpp.write_bytes(body);self.replay_cpp.chmod(self.actual_cpp.stat().st_mode&0o777)
            need(self.replay_cpp.read_bytes()==body,"entire actual C++ compiler output copied without execution")
        else:
            need(requested[0]==str(self.replay_cpp) and self.replay_cpp.read_bytes()==self.inputs.bind(self.actual_cpp),
                 "same complete original C++ reference image")
        self.bindings.append(dict(index=self.at,actual_pid=receipt["pid"],actual_argv=old["argv"],replay_requested_argv=requested))
        self.at+=1
        result=types.SimpleNamespace(returncode=old["exit_code"],stdout=streams["stdout"],stderr=streams["stderr"])
        need(not kwargs.get("check") or result.returncode==0,"original checked successful reference")
        return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("abi-repository","native-source","support","capsule","stage","records","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--reader-sha256",required=True);a=p.parse_args()
    for name in ("abi_repository","native_source","support","capsule","stage","records"):
        setattr(a,name,getattr(a,name).resolve(strict=True))
    own=Path(__file__).resolve();need(sha(own.read_bytes())==a.reader_sha256,"complete explicitly pinned independent reader")
    common=a.native_source/"common.py";raw=common.read_bytes()
    need(sha(raw)=="b2bbb1b56c7afb09dc3c466c153122b63240e0f1c1c0cf2139eff888e78b3ad1","fixed complete native source common")
    C=types.ModuleType("common");C.__file__=str(common);exec(compile(raw,str(common),"exec"),C.__dict__)
    previous=sys.modules.get("common");sys.modules["common"]=C
    try:F=C.load(a.native_source/"source_stage.py","pure_full_source_stage","92615c2d7de1f4920522ccb639ea8f952e13da156e725b7dcdb1a873d7e78a46")
    finally:
        if previous is None:sys.modules.pop("common",None)
        else:sys.modules["common"]=previous
    out=a.output.absolute();need(not out.exists(),"fresh independent native11 replay");out.mkdir(parents=True)
    result=dict(schema="heptatorch.generator131.original11.independent-pure.v1",status="FAIL",error=None,
       native_executed=False,Torch_executed=False,original131_qualified=False,original35_qualified=False,
       historical_full20_source_lineage_replayed=False,full_pytorch_rewrite_complete=False)
    code=1
    with C.abi(a.abi_repository,replay=True) as modules:
        S=modules["support"];inputs=S.Inputs()
        try:
            inputs.bind(own,a.reader_sha256);C.rebind(S,modules["admission_inputs"],inputs)
            C.own_sources(S,inputs,"578221a1bd1c2afa9da24b1a7144bad80e3981d8d3aa5192e57bb620a9f4b0f2")
            native=json.loads(inputs.bind(a.records/"report.json"))
            need(native["status"]=="PASS_ALL_ORIGINAL11_NATIVE_COMPARISONS_ON_EXACT2662"
                 and native["cases"]==11 and native["frames"]==1715 and native["exact_output_values"]==121611
                 and native["full_rng_state_checks"]==471 and native["full_pool_failure_rollbacks"]==72
                 and native["all_actual_inputs_unchanged"] is True,"complete original native11 actual report")
            C.rebind(S,native["inputs"],inputs)
            source=F.verify(S,modules["stage"],a.stage,a.support,a.capsule,inputs)
            group=native["group"];package=a.stage/"qualifier"
            with C.qualifier(S,package,inputs) as originals:
                originals["observe"].require_children(group["native_children"],S.IMAGE)
                base=S.module(package/"client.py","client",inputs)
                Session,instances=modules["pure59"].replay_sessions(base.Session,group["native_children"],
                                                                a.records/"native11/native",inputs)
                kernel=KernelReplay(S,a.records/"actual-system-observations",inputs,group["native_children"])
                base.Session=kernel.session(Session);sys.modules["client"]=base
                reference=S.module(package/"reference.py","reference",inputs);sys.modules["reference"]=reference
                original=S.module(package/"qualify.py","unchanged_native11_independent_replay",inputs)
                target=out/"original";transport=ReferenceReplay(S,C,a.records,group,target,inputs)
                reference.subprocess=transport;original.subprocess=transport;kernel.install(original)
                argv=[str(package/"qualify.py"),"--build",str(a.capsule/"native"),"--output",str(target)]
                with originals["run"].entry_output(out,argv):returned=original.main()
                need(returned is None and transport.at==len(transport.rows) and len(instances)==5
                     and all(x.closed for x in instances) and sum(x.frames for x in instances)==1715,
                     "all unchanged original11 assertions and every actual frame reexecuted")
                actual=inputs.bind(a.records/"native11/original/report.json")
                replayed=inputs.bind(target/"report.json")
                need(replayed==actual,"entire original native11 result reproduced byte for byte")
                kernel_summary=kernel.complete()
                with S.fixture_modules(a.support,inputs):
                    reader=S.module(package/"qualification-raw-reader.py","complete_original_generator_raw_reader",inputs)
                    frames=reader.children(a.records/"native11/native",group["native_children"],
                                           originals["observe"],None,[S.IMAGE]*5,inputs)
                    need(frames==1715,"all original raw frame and full RNG Owner endpoints independently decoded")
            need(F.verify(S,modules["stage"],a.stage,a.support,a.capsule,inputs)==source,"whole source and capsule unchanged")
            result.update(status="PASS_COMPLETE_ORIGINAL11_ASSERTIONS_AND_RAW_OWNER_REPLAY",cases=11,
              frames=1715,exact_output_values=121611,full_rng_state_checks=471,full_pool_failure_rollbacks=72,
              complete_Owner_endpoints=3430,original_report=S.pin(actual),replayed_report=S.pin(replayed),
              actual_kernel_replay=kernel_summary,reference_processes=transport.at,
              explicit_reference_path_bindings=transport.bindings,all_inputs_unchanged=True)
            inputs.finish();code=0
        except BaseException:result["error"]=traceback.format_exc()
        finally:
            result["inputs"]=dict(inputs.rows);S.save(out/"report.json",result)
    print(json.dumps({key:result.get(key) for key in ("status","cases","frames","native_executed","original131_qualified")},sort_keys=True))
    if result["error"]:print(result["error"],file=sys.stderr)
    return code
if __name__=="__main__":raise SystemExit(main())
