#!/usr/bin/env python3
"""Replay all original normal matmul wire bytes and complete Owners without starting any process."""
import sys
AUDIT=dict(process_attempts=0,torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1
        raise RuntimeError('pure replay cannot create a process')
    if event=='import' and args and (args[0]=='torch' or str(args[0]).startswith('torch.')):
        AUDIT['torch_import_attempts']+=1
        raise RuntimeError('pure replay cannot import Torch')
sys.addaudithook(audit)
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import traceback
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
INPUTS={}
def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),'ordinary complete pure input')
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'unchanged whole read')
    row=dict(**pin(raw),mode=stat.S_IMODE(a.st_mode))
    old=INPUTS.setdefault(str(path),row);need(old==row,'complete input never changes')
    return raw
def load(path,name):
    raw=read(path);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    need(read(path)==raw,'full imported source stable');return m
def inventory(root):
    paths=[]
    for p in sorted(root.rglob('*')):
        need(not p.is_symlink(),'no native symlink')
        if p.is_file():read(p);paths.append(str(p))
    return paths
def frames(raw,magic):
    at=0;result=[]
    while at<len(raw):
        need(at+16<=len(raw),'complete actual framing header')
        observed,size=struct.unpack_from('<8sQ',raw,at)
        need(observed==magic and 32<=size<=1<<20 and at+16+size<=len(raw),'full actual wire frame extent')
        result.append(raw[at+16:at+16+size]);at+=16+size
    need(at==len(raw),'no unconsumed physical bytes');return result
class Replay:
    def __init__(self,binary,directory,original):
        self.directory=directory;directory.mkdir(parents=True,exist_ok=False)
        self.rows=json.loads(read(original/'frames.json'))
        self.requests=frames(read(original/'raw/requests.frames.bin'),b'HTOWNR01')
        self.responses=frames(read(original/'raw/responses.frames.bin'),b'HTOWNS01')
        self.transport=json.loads(read(original/'raw/transport.json'))
        need(len(self.rows)==len(self.requests)==len(self.responses)==self.transport['frames'],'every original raw frame present once')
        need(self.transport['exit_code']==0 and self.transport['responses_before_stdin_eof']
             and self.transport['executable_sha256']==pin(read(binary))['sha256'],'whole original actual child and native identity')
        self.pid=self.transport['pid'];self.exit_code=None;self.at=0;self.cache={}
        self.current=self.decode(self.rows[0]['before'])
        self.physical_owner_bytes_replayed=0
    def decode(self,row):
        p=Path(row['archive']['path']);compressed=read(p)
        need(pin(compressed)=={k:row['archive'][k] for k in ('bytes','sha256')},'complete actual compressed Owner')
        key=row['raw']['sha256']
        if key not in self.cache:
            raw=gzip.decompress(compressed);need(pin(raw)==row['raw'],'every complete original Owner byte')
            self.cache[key]=raw
        raw=self.cache[key]
        need(len(raw)==row['length'] and ((row['pointer']==0)==(row['length']==0)) and row['live']==1,'actual Owner mapping/length/liveness')
        return dict(pointer=row['pointer'],length=row['length'],live=row['live'],bytes=raw)
    def owner(self):return self.current
    def exchange(self,packet):
        need(self.at<len(self.rows),'pure reader cannot invent a frame')
        row=self.rows[self.at];expected=self.requests[self.at];response=self.responses[self.at]
        need(row['frame']==self.at+1 and packet==expected and pin(packet)==row['request']
             and pin(response)==row['response'],'entire original native request/response match independently regenerated normal call')
        need(self.current==self.decode(row['before']),'every before Owner equals the preceding actual after Owner')
        self.current=self.decode(row['after']);self.at+=1
        self.physical_owner_bytes_replayed+=row['before']['length']+row['after']['length']
        transport=self.transport['rows'][self.at-1]
        need(transport==dict(frame=self.at,pid=self.pid,response_bytes=len(response),stdin_open=True),'complete actual per-frame receipt')
        return response
    def finish(self):
        need(self.at==len(self.rows),'all original frames consumed')
        self.exit_code=self.transport['exit_code']
        (self.directory/'replay.json').write_text(json.dumps(dict(original_actual_native_pid=self.pid,
            replay_frames=self.at,whole_owner_endpoints=2*self.at,logical_owner_bytes=self.physical_owner_bytes_replayed,
            new_native_executed=False),indent=2)+'\n')
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated pure process')
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('native-directory','observer-directory','build-directory','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.layout2970-original-unary216-complete-independent-physical-replay.v1',status='FAIL',error=None,
        native_executed=False,Torch_executed=False,actual_fixed_Torch_numeric_join=False,full_pytorch_rewrite_complete=False)
    try:
        native=a.native_directory.resolve(strict=True);source=a.observer_directory.resolve(strict=True);build=a.build_directory.resolve(strict=True)
        files=inventory(native);inventory(source);read(__file__)
        observed_raw=read(native/'report.json');observed=json.loads(observed_raw)
        need(observed['status']=='PASS_FINITE_F64_UNARY_INPUT_MATMUL_AD' and observed['cases']==len(observed['rows'])==observed['full_scope_cases']==216 and observed['diagnostic_prefix'] is False and observed['failed']==[] and observed['frames']==31976 and observed['complete_Owner_endpoints']==63952 and observed['tail_clone_depth']==2 and observed['input_unary_DAGs'] is True,'whole original successful normal scope')
        build_raw=read(build/'build.json');build_report=json.loads(build_raw);binary=build/'heptatorch';runtime=build/'runtime.hepta'
        need(build_report['status']=='PASS_NATIVE_BUILD_ONLY' and pin(build_raw)==observed['build']
             and pin(read(binary))==observed['native'] and pin(read(runtime))==observed['source']
             and build_report['native_sha256']==observed['native']['sha256']
             and build_report['source_sha256']==observed['source']['sha256'],'complete actual image/source/build identities')
        need(pin(observed_raw)==dict(bytes=69346175,sha256='e5a323dfbee0f415f964847c74d33c213004f3405e1883d53b7445a988cefc32'),'entire original completed native216 report')
        need(build_report['functions']==2970 and build_report['units_planned']==56 and not build_report['objects_reused'] and build_report['all_inputs_unchanged'],'complete actual cold admission')
        need(observed['source']==dict(bytes=9708168,sha256='f2f3aff34f2c672ead4c1addad55e99973ea55a7c62d7b8f2c8c562cc9136aa7') and observed['native']['sha256']=='ff89975c9904cbedcd7201688bc019019efedcd57380593cdb745083e29dafab','exact whole2970 source and image')
        need(set(observed['sources'])=={str(p) for p in source.iterdir() if p.is_file()} and len(observed['sources'])==21,'exact full unary-input DAG observer census')
        for path,wanted in observed['sources'].items():need(pin(read(Path(path)))==wanted,'all original native observer source inputs')
        probe=load(source/'native48.py','unaltered_actual_native48_body')
        wire=probe.mod('protocol');memory=probe.mod('memory');lifetime=probe.mod('lifetime');observer=probe.mod('probe')
        plan=json.loads(read(native/'literal-cases.json'));need(plan==dict(cases=probe.literals(),full_scope=216,selected_prefix=216) and len(plan['cases'])==216,'whole original literals independently regenerated from unchanged source')
        original_session=wire.Session;sessions=[];rows=[]
        try:
            for index,spec in enumerate(plan['cases']):
                original=native/('%02d'%index)
                def session(binary,*,directory,original=original):
                    r=Replay(binary,directory,original);sessions.append(r);return r
                wire.Session=session
                row=probe.execute(binary,out/('%02d'%index),index,spec,wire,memory,lifetime,observer)
                need(row==observed['rows'][index]==json.loads(read(original/'report.json')),'entire original normal numerical/metadata/lifetime report reproduced from raw bytes')
                recreated=json.loads((out/('%02d'%index)/'frames.json').read_bytes())
                original_frames=json.loads(read(original/'frames.json'))
                def norm(frame):
                    return {k:({n:v for n,v in value.items() if n!='archive'} if k in ('before','after') else value) for k,value in frame.items()}
                need(list(map(norm,recreated))==list(map(norm,original_frames)),'every original frame and full Owner pin independently reproduced')
                rows.append(dict(index=index,name=spec['name'],frames=row['frames'],original_actual_native_pid=row['actual_pid'],
                    original_case_report=pin(read(original/'report.json')),new_native_executed=False))
                sessions[-1].cache.clear()  # Only the completed, fully validated original case's Owner bytes are released.
                completed=sessions[-1]
                need(completed.at==len(completed.rows) and completed.exit_code==0,'release only fully consumed successful replay memory')
                completed.current=None
                completed.rows.clear()
                completed.requests.clear()
                completed.responses.clear()
                completed.transport.clear()
                print(json.dumps(dict(case=index,name=spec['name'],status='PASS_COMPLETE_RAW_AND_OWNER_REPLAY',frames=row['frames'])),flush=True)
        finally:wire.Session=original_session
        need(len(sessions)==216 and sum(s.at for s in sessions)==observed['frames'],'all original216 native sessions and frames')
        need(AUDIT==dict(process_attempts=0,torch_import_attempts=0),'earliest pure audit observed no process or Torch')
        need(files==inventory(native),'exact native physical census unchanged')
        for path,wanted in list(INPUTS.items()):
            need(pin(read(Path(path)))=={k:wanted[k] for k in ('bytes','sha256')},'every complete pure input unchanged')
        report.update(status='PASS_ALL216_COMPLETE_F64_UNARY_INPUT_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY',cases=216,
            frames=observed['frames'],Owner_endpoints=2*observed['frames'],physical_files=len(files),
            logical_Owner_bytes=sum(s.physical_owner_bytes_replayed for s in sessions),rows=rows,
            source=observed['source'],native=observed['native'],original_report=pin(observed_raw),inputs=INPUTS,
            all_inputs_unchanged=True,complete_original_case_reports_equal=True,audit=AUDIT)
    except BaseException:report['error']=traceback.format_exc();report['audit']=AUDIT
    (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:report.get(k) for k in ('status','cases','frames','Owner_endpoints','physical_files','logical_Owner_bytes','error','audit')}),flush=True)
    return int(report['status']!='PASS_ALL216_COMPLETE_F64_UNARY_INPUT_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY')
if __name__=='__main__':raise SystemExit(main())
