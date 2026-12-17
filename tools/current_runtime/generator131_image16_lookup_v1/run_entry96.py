#!/usr/bin/env python3
"""Execute original entry59 and original dispatcher37 with independent births.

The full original run.entry59 and controls.run functions do the assertions.
This wrapper binds prepared sources and observes the original subprocesses.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import struct
import sys
import time
import traceback
import types

IMAGE='adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'
PROBE='2f68bf2ff9457e4e4eb9324dcb6e8d59caa2dbbebae34cd38e601c8623c8d8b1'
REORDER='b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893'
SOURCE='b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'

def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load_module(path,raw,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),'exec'),module.__dict__);return module

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--prepared',type=Path,required=True)
    ap.add_argument('--expected-preparation-sha256',required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'Python -I -S -B')
    prepared=args.prepared.resolve(strict=True);output=args.output.absolute()
    need(output.resolve()==output and not output.is_relative_to(prepared),'fresh disjoint result directory')
    output.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.generator131-image16.original-entry96.v1',status='FAIL_ORIGINAL_ENTRY96',
        groups={},error=None,original131_qualification=False,original35_qualification=False,
        numerical_qualification_transferred=False,Torch_executed=False,full_pytorch_rewrite_complete=False,
        inputs={},original_process_identity_derived_from_hardware_observer=False)
    started=time.monotonic();capture=None;success=False;source_inputs=None
    old_modules={name:sys.modules.get(name) for name in ('admission','observe','processes','client','reference')}
    def bind(path,pin=None):
        path=Path(path).absolute();need(path.resolve(strict=True)==path,'canonical original input')
        before=path.lstat();raw=path.read_bytes();after=path.lstat()
        need(stat.S_ISREG(before.st_mode) and all(getattr(before,k)==getattr(after,k) for k in
            ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable full original input')
        row=dict(**identity(raw),mode=stat.S_IMODE(after.st_mode))
        need(pin is None or row['sha256']==pin,'fixed original input: '+str(path))
        need(report['inputs'].setdefault(str(path),row)==row,'original input remains identical')
        return raw
    try:
        bind(Path(__file__))
        prep=json.loads(bind(prepared/'source-admission.json',args.expected_preparation_sha256))
        need(prep['status']=='PASS_COMPLETE_SOURCE_INVERSES_PREPARED_NOT_RUN'
             and prep['actual_native_processes']==0 and prep['complete_inputs_unchanged'], 'complete explicit original source preparation')
        for name,pin in prep['inputs'].items():
            bind(name,pin['sha256']);need(report['inputs'][name]==pin,'entire fixed preparation input')
        for relative,pin in prep['active_files'].items():
            bind(prepared/relative,pin['sha256'])
            need(report['inputs'][str(prepared/relative)]==pin,'entire executed source/tool bytes and mode')
        active=prepared/'active-source'
        admission=load_module(active/'admission.py',bind(active/'admission.py'),'admission')
        sys.modules['admission']=admission
        observe=load_module(active/'observe.py',bind(active/'observe.py'),'observe');sys.modules['observe']=observe
        processes=load_module(active/'processes.py',bind(active/'processes.py'),'processes');sys.modules['processes']=processes
        runner=load_module(active/'run.py',bind(active/'run.py'),'original_generator_run')
        controls=load_module(active/'controls.py',bind(active/'controls.py'),'original_generator_controls')
        births_path=Path(__file__).with_name('births.py')
        births=load_module(births_path,bind(births_path),'independent_original_births')
        allowed={IMAGE,PROBE,REORDER,admission.COMPILER,admission.LINKER,admission.RUNTIME_LINKER,admission.OLD_LINKER}
        capture=births.Births(output/'original-process-births',allowed)
        processes.subprocess=capture
        controls.subprocess=capture
        original_load=runner.loaded_module
        def observed_load(path,raw,name):
            module=original_load(path,raw,name)
            if name=='client':module.subprocess=capture
            return module
        runner.loaded_module=observed_load
        source_inputs=admission.Inputs()
        for relative,pin in prep['active_files'].items():source_inputs.bind(prepared/relative,pin['sha256'])
        owner=load_module(active/'tensor_owner.py',bind(active/'tensor_owner.py'),'original_complete_tensor_owner')
        owner.bind_profile(SOURCE,IMAGE,2831)
        cold=Path(prep['cold']);owner.pin_profile(cold/'native/heptatorch',cold/'native/runtime.hepta')
        actual_args=types.SimpleNamespace(build_directory=Path(prep['production_cold'])/'native',stack_build=prepared/'stack-build')
        entry,tools=runner.entry59(actual_args,source_inputs,output/'entry59')
        report['groups']['entry59']=entry;save(output/'report.json',report)
        need(entry['status']=='PASS' and entry['cases']==59,'every original entry59 assertion')
        client=admission.loaded_module(active/'client.py',source_inputs.bind(active/'client.py',runner.ORIGINALS['client.py']),
                                      'original_packet_for_dispatch_controls')
        dispatch=controls.run(output/'dispatch37',cold/'native/heptatorch',IMAGE,client.packet,owner,tools)
        report['groups']['dispatch37']=dispatch
        need(dispatch['status']=='PASS' and dispatch['case_count']==37 and dispatch['production_cases']==6
             and dispatch['qualification_abi_cases']==31,'all original dispatcher37 assertions')
        need(tools.probe_image==PROBE and tools.reordered_image==REORDER,'both newly linked original variants equal their complete bound images')
        tools.require_complete()
        tool_rows=list(tools.rows)
        session_rows=entry['native_children']+dispatch['native_children']
        need(len(tool_rows)==102 and len(session_rows)==8,'complete 102 tool/probe and 8 original Session calls')
        capture_rows=capture.finish(True)
        need(len(capture_rows)==110 and len({r['pid'] for r in capture_rows})==110,'all independent original Popen births')
        by_pid={row['pid']:row for row in capture_rows}
        needed={row['pid'] for row in tool_rows+session_rows}
        need(set(by_pid)==needed,'both directions of original process population')
        expected=[];tool_probe_count=0;tool_control_count=0
        for row in tool_rows:
            birth=by_pid[row['pid']];directory=Path(row['directory'])
            need(birth['actual_proc_exe']['sha256']==row['binary_sha256']==row['proc_exe_sha256']
                 and birth['exit_code']==row['exit_code'],'complete original tool process identity/exit join')
            data=(directory/'input.bin').read_bytes();out=(directory/'stdout.bin').read_bytes();err=(directory/'stderr.bin').read_bytes()
            need(identity(data)==dict(bytes=row['input_bytes'],sha256=row['input_sha256'])
                 and identity(out)==dict(bytes=row['stdout_bytes'],sha256=row['stdout_sha256'])
                 and identity(err)==dict(bytes=row['stderr_bytes'],sha256=row['stderr_sha256']),'all original tool streams through EOF')
            if row['binary_sha256']==PROBE:
                need(row['kind']=='qualification-owned-step-probe' and row['exit_code']==0,'fixed original ABI probe execution')
                st,body,cap,entropy=struct.unpack_from('<4Q',data)
                need(len(data)==32+st+body+entropy,'entire original four-length probe request')
                # All 47 original entry probes use Generator/invalid/empty
                # owners. All 31 dispatcher probes either fail owner routing,
                # fail frame_valid, or have <32 output bytes before entry.
                # The complete original source-specific predicate is checked
                # below; no trace row is used to choose this zero-entry scope.
                state=data[32:32+st];request=data[32+st:32+st+body]
                is_generator=state[:8]==b'HTCGST01'
                is_tensor=len(state)>=139272 and state[64:72]==b'HTSINT02' and state[139264:139272]==b'HTOSIN02'
                cg_request=len(request)>=8 and request[:8]==b'HTCGEN01'
                valid_tensor_frame=(len(request)>=32 and request[:8]==b'HTORCH03'
                    and struct.unpack_from('<Q',request,16)[0]==len(request)
                    and struct.unpack_from('<Q',request,24)[0]==0
                    and len(request)==32+64*struct.unpack_from('<Q',request,8)[0])
                reaches_entry=(not is_generator and (not state or is_tensor) and not (not state and cg_request)
                               and cap>=32 and valid_tensor_frame)
                need(not reaches_entry,'original ABI probe is outside the Tensor entry domain')
                expected.append(dict(pid=birth['pid'],start_ticks=birth['start_ticks'],image_sha256=PROBE,
                                     exit_code=row['exit_code'],minimum_entry_calls=0,wire_sha256_counts={},
                                     original_population='original ABI probe; source-derived Tensor-entry exclusion'))
                tool_probe_count+=1
            else:tool_control_count+=1
        positive_cases={'tensor-owner-rejects-cg-create','tensor-owner-rejects-cg-system-seed','empty-cg-stats-then-tensor'}
        source_domains=[]
        for index,row in enumerate(session_rows):
            birth=by_pid[row['pid']]
            need(birth['actual_proc_exe']['sha256']==row['proc_exe_sha256']==row['expected_image_sha256']
                 and birth['exit_code']==0,'original Session identity/exit')
            origin=output/'entry59/native' if index<2 else output/'dispatch37/native'
            wire_counts=Counter();frames=row['frames'];request_stream=hashlib.sha256();response_stream=hashlib.sha256()
            for frame in frames:
                directory=origin/frame['directory'];wire=(directory/'request.bin').read_bytes();reply=(directory/'response.bin').read_bytes()
                need(identity(wire)==dict(bytes=frame['request_bytes'],sha256=frame['request_sha256'])
                     and identity(reply)==dict(bytes=frame['response_bytes'],sha256=frame['response_sha256']),
                     'entire original Session request/response frames')
                need(wire[:8]==b'HTOWNR01' and struct.unpack_from('<Q',wire,8)[0]==len(wire)-16
                     and reply[:8]==b'HTOWNS01' and struct.unpack_from('<Q',reply,8)[0]==len(reply)-16,'original whole frame envelopes')
                request_stream.update(wire);response_stream.update(reply)
                for side in ('owner_before','owner_after'):
                    owner_raw=frame[side]['raw'];compressed=(origin/owner_raw['path']).read_bytes();decoded=gzip.decompress(compressed)
                    need(identity(decoded)==dict(bytes=owner_raw['bytes'],sha256=owner_raw['sha256']),
                         'every complete original Owner through gzip CRC and EOF')
                body=wire[16:]
                tensor_entry=(body[:8]==b'HTORCH03' and frame['owner_before']['family'] in ('empty','tensor'))
                if tensor_entry:
                    need(row['case'] in positive_cases and frame['actual_status']==0,'original successful Tensor-domain control')
                    wire_counts[identity(body)['sha256']]+=1
            need(request_stream.hexdigest()==row['request_stream_sha256'] and response_stream.hexdigest()==row['response_stream_sha256'],
                 'entire original Session stream digests')
            count=sum(wire_counts.values());need(count==(2 if row['case'] in positive_cases else 0),'complete source-derived Tensor request population')
            expected.append(dict(pid=birth['pid'],start_ticks=birth['start_ticks'],image_sha256=row['proc_exe_sha256'],
                exit_code=0,minimum_entry_calls=count,wire_sha256_counts=dict(wire_counts),original_case=row['case']))
            source_domains.append(dict(case=row['case'],tensor_requests=count,frames=len(frames)))
        need(tool_probe_count==78 and tool_control_count==24 and len(expected)==86,'all fixed-image and tool-only original processes')
        save(output/'expected-native-processes.json',expected)
        save(output/'original-source-domains.json',dict(sessions=source_domains,probe_zero_entry_processes=78,
            native_processes=86,independent_original_births=110,all_original_Tensor_requests=6,
            observer_output_used_to_derive_expected_population=False))
        report.update(status='PASS_ORIGINAL_ENTRY59_AND_DISPATCH37',cases=96,original_entry_cases=59,
            original_dispatch_cases=37,actual_native_processes=110,actual_original_ABI_probes=78,
            actual_original_Session_processes=8,actual_tool_only_processes=24,
            expected_hardware_matched_processes=86,source_domain_tensor_requests=6,
            actual_source_domains=source_domains,complete_original_streams_and_owners_readback=True,
            family_observation_qualification='PENDING_INDEPENDENT_TRACE_CONSUMER')
        success=True
    except BaseException:
        report['error']=traceback.format_exc()
    finally:
        if capture is not None:
            try:report['original_processes']=capture.finish(success)
            except BaseException:report['birth_finish_error']=traceback.format_exc();success=False
        if source_inputs is not None:
            try:
                checks=source_inputs.unchanged();report['original_program_input_checks']=checks
                need(checks and all(checks.values()),'all inputs read by the original program unchanged')
            except BaseException:report['original_input_error']=traceback.format_exc();success=False
        try:
            for path,row in list(report['inputs'].items()):bind(path,row['sha256'])
            report['all_inputs_unchanged']=True
        except BaseException:report['input_recheck_error']=traceback.format_exc();success=False
        for name,old in old_modules.items():
            if old is None:sys.modules.pop(name,None)
            else:sys.modules[name]=old
        if not success:report['status']='FAIL_ORIGINAL_ENTRY96'
        report['elapsed_seconds']=time.monotonic()-started;save(output/'report.json',report)
        print(json.dumps({k:report.get(k) for k in ['status','cases','actual_native_processes','family_observation_qualification','error']},sort_keys=True))
    return 0 if success else 1

if __name__=='__main__':raise SystemExit(main())
