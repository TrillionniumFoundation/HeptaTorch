#!/usr/bin/env python3
"""Read back the original twelve clear captures from a completed 842-case run.

This verifier starts no native processes, creates no replay, and adds no cases
to the original population. Every selected frame and source identity is reread.
"""
import argparse,ast,json,struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import helpers as H
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--qualification',type=Path,required=True)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--source-index-sha256',required=True)
    parser.add_argument('--native-build',type=Path,required=True)
    parser.add_argument('--expected-native-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    H.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and not sys.flags.optimize,'use unoptimized Python -I -S -B')
    plan,originals,C=H.inputs()
    root=args.qualification.resolve(strict=True);source=args.source.resolve(strict=True)
    native_root=args.native_build.resolve(strict=True);output=args.output.resolve()
    H.need(not output.exists() and not output.is_relative_to(root)
           and not output.is_relative_to(source),'fresh separate readback output')
    index_raw=(source/'SOURCE_INDEX.json').read_bytes();index=json.loads(index_raw)
    H.need(H.pin(index_raw)['sha256']==args.source_index_sha256 and
           index['schema']=='heptatorch.integrated-compat.source110.r53.v1' and
           index['status']=='PASS_INTEGRATED_SOURCE_ONLY' and index['unit_count']==64,
           'explicit complete source index')
    candidate=source/'candidate';C.source_tree(candidate,index['files'])
    binary=native_root/'heptatorch';native=C.file_pin(binary)
    H.need(native['sha256']==args.expected_native_sha256,'explicit actual ELF identity')
    cold=C.read(native_root/'build.json');parent=C.read(root/'REPORT.json')
    H.need(cold['status']=='PASS_NATIVE_BUILD_ONLY' and cold['all_inputs_unchanged'] and
           not cold['objects_reused'] and len(cold['processes'])==65 and
           native=={'bytes':cold['native_bytes'],'sha256':cold['native_sha256']},'actual cold image')
    H.need(parent['status'] in ('PASS','FAIL') and len(parent['groups'])==7 and
           parent['total_planned']==842 and parent['native_execution_started'] and
           parent['native']==native and parent['source_index']==H.pin(index_raw),
           'completed original 842 population bound to these source/image bytes')
    H.need((root/'SOURCE_INDEX.original.json').read_bytes()==index_raw and
           (root/'BUILD.original.json').read_bytes()==(native_root/'build.json').read_bytes(),
           'exact saved source/build receipts')
    prefix='source82/tools/current_runtime/source/'
    manifest_raw=(candidate/(prefix+'manifest.json')).read_bytes();manifest=json.loads(manifest_raw)
    H.need(cold['manifest_sha256']==H.pin(manifest_raw)['sha256'] and
           cold['source_sha256']==manifest['runtime']['sha256'] and cold['limits']==index['limits']
           and len(cold['limits'])==14 and cold['limits']['image_bytes']==16777216 and
           len(cold['units'])==len(manifest['units'])==64 and
           all(a['name']==b['name'] and a['source_sha256']==b['sha256']
               for a,b in zip(cold['units'],manifest['units'])),'complete native64 source binding')
    H.need(all(p['started'] and p['exit_code']==0 and p['stdout_EOF'] and p['stderr_EOF']
               and p['stderr_bytes']==0 and not p.get('timed_out',False) for p in cold['processes']),
           'all65 original native tool outcomes')
    adapter_path='tests/integrated_gradient_clear_r53_v1/run.py'
    qpath='tests/integrated_qualification_r53_v2/run.py'
    qfrozen='tests/integrated_qualification_r53_v2/FROZEN_INPUTS.json'
    H.need((root/'CONTROLLER-run.py').read_bytes()==originals[qpath] and
           (root/'CONTROLLER-FROZEN_INPUTS.json').read_bytes()==originals[qfrozen],
           'exact original executing 842 controller')
    original,adapter=originals[H.PROBE],originals[adapter_path]
    start=b'    for source_name, target_name, rank in CASES:\n';stop=b'    unchanged ='
    H.need(original[original.index(start):original.index(stop)]==
           adapter[adapter.index(start):adapter.index(stop)],'entire original case loop unchanged')
    for raw in (original,adapter):
        declarations=[n.value for n in ast.parse(raw).body if isinstance(n,ast.Assign)
                      and any(isinstance(t,ast.Name) and t.id=='CASES' for t in n.targets)]
        H.need(len(declarations)==1 and [list(c) for c in ast.literal_eval(declarations[0])]==plan['cases'],
               'all original six case declarations unchanged')
    reader=H.module('original_842_reader',H.REPOSITORY/qpath,originals[qpath])
    page=H.module('original_page_reader',H.REPOSITORY/H.SUPPORT,originals[H.SUPPORT])
    identities=[page.case_id(c) for c in plan['cases']]
    before={str(binary):native,str(source/'SOURCE_INDEX.json'):H.pin(index_raw),
            str(native_root/'build.json'):C.file_pin(native_root/'build.json'),
            **{str(H.REPOSITORY/n):H.pin(v) for n,v in originals.items()},
            **{str(p):C.file_pin(p) for p in (Path(__file__),H.HERE/'helpers.py',H.HERE/'FROZEN_TESTS.json',
                root/'REPORT.json',root/'CUSTODY.json',root/'PLAN.json',root/'BUILD.original.json',
                root/'SOURCE_INDEX.original.json',root/'CONTROLLER-run.py',root/'CONTROLLER-FROZEN_INPUTS.json')}}
    results=[]
    for role in plan['roles']:
        name=role+'-gradient_clear6';directory=root/name
        for path in directory.rglob('*'):
            H.need(not path.is_symlink(),'ordinary capture evidence')
            if path.is_file():before[str(path)]=C.file_pin(path)
        process_path=root/(name+'.process.json')
        before[str(process_path)]=C.file_pin(process_path)
        process=C.read(process_path)
        H.need(process['started'] and process['exit_code']==0 and process['stdout_EOF']
               and process['stderr_EOF'] and not process['timed_out'] and process['status']=='PASS'
               and process['stderr']['bytes']==0,'actual clean original probe process')
        original_result=reader.read_result(directory,'gradient_clear6',6,native,C)
        report=C.read(directory/'REPORT.json')
        H.need([r['case'] for r in report['cases']]==identities and
               report['client_files']=={n.removeprefix(role+'/'):p for n,p in index['files'].items()
                                       if n.startswith(role+'/')},'exact six cases and selected client14')
        H.need((directory/'CONTROLLER.py').read_bytes()==adapter and
               (directory/'RUNNER.py').read_bytes()==originals[H.SUPPORT] and
               (directory/'FROZEN_PROBE.py').read_bytes()==original,'all saved complete controller sources')
        cases=[]
        for case,declared in zip(report['cases'],plan['cases']):
            trace=directory/case['case']/'capture'
            streams=page.frames(trace,native);terminal=C.trace_record(page,trace,native)
            expected={'float16':'003c0040','bfloat16':'803f0040',
                      'complex64':struct.pack('<4f',1,2,2,-1).hex(),
                      'complex128':struct.pack('<4d',1,2,2,-1).hex()}[declared[0]]
            H.need(case['status']=='PASS' and case['clear_error'] is None and
                   case['gradient_is_None'] is True and case['gradient_bytes_after'] is None
                   and case['gradient_bytes_before']==expected and case['native_audit'] is True,
                   'actual original cast-VJP/gradient-clear/ownership outcome')
            H.need(case['frame_count']==streams['frame_count'] and
                   case['request']==streams['request']['pin'] and
                   case['response']==streams['response']['pin'],'all raw original frame bytes')
            cases.append({'case':case['case'],'status':'PASS','gradient_bytes_before':expected,
                          'gradient_is_None':True,'native_audit':True,'capture':terminal,
                          'independent_replay_performed':False})
        results.append({'role':role,'original_result':original_result,'process':C.file_pin(process_path),
                        'passed':len(cases),'total':6,'cases':cases})
    C.source_tree(candidate,index['files'])
    H.need(not C.unchanged(before),'every source/controller/capture/native input unchanged')
    output.mkdir(parents=True)
    result={'schema':'heptatorch.integrated-highcomplex.existing-clear12-readback.r53.v1',
            'status':'PASS_EXISTING_CLEAR12_CAPTURE_READBACK','native':native,'source_index':H.pin(index_raw),
            'parent_842_report':C.file_pin(root/'REPORT.json'),'parent_842_status':parent['status'],
            'parent_case_total':842,'native_processes_started_by_this_verifier':0,
            'additional_cases_counted':0,'independent_clear_replay_performed':False,
            'passed':12,'total':12,'clients':results,'all_inputs_unchanged':True,
            'input_files':before,'full_pytorch_rewrite_complete':False}
    C.write(output/'REPORT.json',result)
    print(C.json_bytes({k:result[k] for k in ('status','native','passed','total',
          'native_processes_started_by_this_verifier','additional_cases_counted')}).decode(),end='')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
