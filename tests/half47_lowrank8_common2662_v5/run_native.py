"""New exact common2662 native observations; original47/239 remain separate gates."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import traceback

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('half47_lowrank_loader_v5',HERE/'loader.py')
L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source-manifest-sha256',required=True)
    parser.add_argument('--capsule',required=True)
    parser.add_argument('--capsule-manifest',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    out=Path(args.output).absolute();out.mkdir(parents=True,exist_ok=False)
    bound=L.setup(args.source_manifest_sha256);c=bound.c
    scenario=L.physical('scenario.py','half47_lowrank_actual_scenario_v5')
    report=dict(schema='heptatorch.Half47.exact-lowrank-native8.v5',status='RUNNING',
        argv=sys.argv,pid=os.getpid(),cwd=str(Path.cwd()),python=str(Path(sys.executable).resolve()),
        flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.flags.dont_write_bytecode),
        platform=platform.platform(),source_manifest_sha256=args.source_manifest_sha256,
        source_inputs=bound.inputs,population_scope=bound.population_scope,cases=[],
        original47_qualified=False,original239_qualified=False,actual_Torch_compared=False,
        full_transition_recomputed=False,full_process_heap_coverage_claimed=False)
    class RecordedNative(bound.native.Native):
        def __init__(self,*values):
            self.capture_count=0;self.capture_stream=None
            super().__init__(*values)
            try:
                self.capture_stream=(self.directory/'owner-captures.jsonl').open('x')
                command=Path('/proc/%d/cmdline'%self.s.pid).read_bytes()
                self.proc=dict(pid=self.s.pid,start_ticks=self.s.start_ticks,
                    actual_cmdline_hex=command.hex(),actual_argv=[v.decode() for v in command.rstrip(b'\0').split(b'\0')],
                    actual_cwd=os.readlink('/proc/%d/cwd'%self.s.pid),
                    actual_exe_sha256=self.s.actual_image_sha256,selected_executable=str(self.s.executable))
                c.need(self.proc['actual_argv']==[str(self.s.executable)],'actual native argv names only the selected ELF')
                c.save(self.directory/'actual-process.json',self.proc)
            except BaseException:
                self.finish()
                raise
        def capture(self,label):
            value=super().capture(label)
            self.capture_stream.write(json.dumps(dict(index=self.capture_count,endpoint=value[1]),
                                                  sort_keys=True,separators=(',',':'))+'\n')
            self.capture_stream.flush();self.capture_count+=1
            return value
        def finish(self):
            try:return super().finish()
            finally:
                if self.capture_stream is not None and not self.capture_stream.closed:self.capture_stream.close()
    try:
        c.need(sys.flags.isolated==1 and sys.flags.no_site==1 and sys.flags.dont_write_bytecode==1,
               'actual outer native controller uses real I S B flags')
        cap=L.capsule(bound,args.capsule,args.capsule_manifest);report['capsule']=cap
        for case in bound.population:
            directory=out/('case-%02d'%case['index'])
            native=RecordedNative(Path(cap['binary']),Path(cap['source']),bound.owner,directory,L.IMAGE)
            result=None
            try:
                blobs=scenario.Tensors(c,directory)
                result=scenario.execute_case(bound,native,case,blobs)
            finally:
                terminal=native.finish()
            result.update(status='PASS_EXACT_NATIVE_ALIAS_VIEW_AND_LIFETIME',actual_process=native.proc,
                transport=terminal,frames=len(native.boundaries),complete_owner_captures=native.capture_count,
                complete_owner_blob_manifest=c.identity(directory/'owner-blob-manifest.json'),
                complete_capture_events=c.identity(directory/'owner-captures.jsonl'),
                tensor_blobs=blobs.files)
            row=c.save(directory/'report.json',result)
            report['cases'].append(dict(index=case['index'],label=case['label'],report=row))
            print(json.dumps(dict(case=case['index'],status=result['status'],frames=result['frames'])),flush=True)
        c.unchanged(bound.inputs);c.unchanged(cap['inputs'])
        report.update(status='PASS_EIGHT_REAL_NATIVE_PROCESSES_COMPLETE_OWNER_AND_LIFETIME',
            native_cases=len(report['cases']),all_source_and_capsule_inputs_physically_unchanged=True,
            independent_pure_replay_completed=False)
        c.save(out/'report.json',report)
        print(json.dumps(dict(status=report['status'],cases=8,source=L.SOURCE,image=L.IMAGE)),flush=True)
        return 0
    except BaseException as error:
        report.update(status='FAIL_PRESERVED_NATIVE8',error=dict(type=type(error).__name__,
            message=str(error),traceback=traceback.format_exc()))
        c.save(out/'failure-report.json',report)
        print(json.dumps(dict(status=report['status'],error=report['error'])),flush=True)
        return 1
if __name__=='__main__':
    raise SystemExit(main())
