#!/usr/bin/env python3
"""Bind one complete native report without changing the fixed whole replay predicates."""
import sys
AUDIT=dict(process_attempts=0,torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','pty.spawn') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1;raise RuntimeError('source and derivation cannot start processes')
    if event=='import' and args and (str(args[0])=='torch' or str(args[0]).startswith('torch.')):
        AUDIT['torch_import_attempts']+=1;raise RuntimeError('source and derivation cannot import Torch')
sys.addaudithook(audit)
import argparse,importlib.util,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
CONTRACTS={
 'clone54':dict(cases=54,frames=7994,owners=15988,status='PASS_FINITE_F64_MATMUL_LEAF_AD',flag='input_clone_DAGs',old_report=dict(bytes=17049334,sha256='a1b7533d542a82745effdb198d5de6c7d6cee39986c9d18d6acbcc8519a92874')),
 'unary216':dict(cases=216,frames=31976,owners=63952,status='PASS_FINITE_F64_UNARY_INPUT_MATMUL_AD',flag='input_unary_DAGs',old_report=dict(bytes=69334443,sha256='4e97188a180d96f97a6f3f40b864b7c32a05632b5218cac020dabacb98eefb58'))}
def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise ValueError('true -I -S -B derivation process')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--variant',choices=tuple(CONTRACTS),required=True);p.add_argument('--source-index-sha256',required=True);p.add_argument('--native-report-sha256',required=True)
    for name in ('native-report','observer-directory','build-directory','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();s=importlib.util.spec_from_file_location('complete2846_pure_derivation_gate',HERE/'source_gate.py');g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
    gate,raws=g.verify(a.source_index_sha256);wanted=CONTRACTS[a.variant];inputs={}
    def bind(path,expected=None):
        path=Path(path);raw=g.read(path);row=g.pin(raw)
        if expected is not None:g.need(row=={k:expected[k] for k in ('bytes','sha256')},'complete fixed derivation input '+str(path))
        entry=dict(**row,mode=stat.S_IMODE(path.stat().st_mode));g.need(inputs.setdefault(str(path),entry)==entry,'input never changes')
        return raw
    native_raw=bind(a.native_report);native=json.loads(native_raw);actual_pin=g.pin(native_raw)
    g.need(actual_pin['sha256']==a.native_report_sha256,'external whole native report pin')
    g.need(native['status']==wanted['status'] and native['cases']==len(native['rows'])==native['full_scope_cases']==wanted['cases'] and native['frames']==wanted['frames'] and native['complete_Owner_endpoints']==wanted['owners'] and native['failed']==[] and native['diagnostic_prefix'] is False and native['tail_clone_depth']==2 and native[wanted['flag']] is True,'entire successful requested scope')
    g.need(native['source']==dict(bytes=9476461,sha256='7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252') and native['native']==dict(bytes=10915840,sha256='c06f9f950bef9913295bb9e564fbfbc21fafe1a6743cadabacc7e5c774e58cf1'),'only exact2846 source and ELF')
    source=a.observer_directory.resolve(strict=True);maps=json.loads(raws['native-source-maps.json'])['variants'][a.variant]
    g.need(set(native['sources'])=={str(source/name) for name in maps} and set(maps)=={p.name for p in source.iterdir() if p.is_file()} and all(not p.is_symlink() for p in source.iterdir()),'whole actual native observer census with exact paths')
    contract=json.loads(raws['durable-observer-contract.json']);scope=contract['variants'][a.variant]
    g.need(str(source)==scope['directory'] and str(a.native_report.resolve(strict=True))==scope['report']['path'] and actual_pin=={k:scope['report'][k] for k in ('bytes','sha256')},'only the exact newly completed durable cohort')
    manifest_raw=bind(Path(contract['manifest']['path']),contract['manifest']);manifest=json.loads(manifest_raw)
    g.need(manifest['schema']=='heptatorch.original-cold-full-tree.v1' and len(manifest['files'])==contract['files']==16075 and len(manifest['directories'])==contract['directories']==837,'entire original completed archive census')
    g.need(len({x['member'] for x in manifest['files']})==len({x['path'] for x in manifest['files']})==len(manifest['files']),'all original archive identities are unique')
    archived=[x for x in manifest['files'] if x['member'].startswith(scope['member_prefix'])]
    g.need(len(archived)==scope['files']==len(maps) and {x['member'][len(scope['member_prefix']):] for x in archived}==set(maps),'all and only original archived observer files')
    archived={x['member'][len(scope['member_prefix']):]:x for x in archived}
    native_archive=[x for x in manifest['files'] if x['path']==str(a.native_report)]
    g.need(len(native_archive)==1 and {k:native_archive[0][k] for k in ('bytes','sha256')}==actual_pin,'whole original archived native report identity')
    for name,w in maps.items():
        path=source/name;bind(path,w);original=archived[name];s=path.lstat()
        identity=[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
        g.need(native['sources'][str(path)]=={k:w[k] for k in ('bytes','sha256')} and {k:original[k] for k in ('bytes','sha256')}=={k:w[k] for k in ('bytes','sha256')},'all original native source bytes and original archived bytes')
        g.need(original['path']==str(path) and original['member']==scope['member_prefix']+name and identity==original['identity'] and stat.S_IMODE(s.st_mode)==original['mode'] and stat.S_ISREG(s.st_mode) and s.st_nlink==1,'exact original durable observer mode and complete physical identity')
    build=a.build_directory.resolve(strict=True);build_raw=bind(build/'build.json',native['build']);b=json.loads(build_raw)
    bind(build/'runtime.hepta',native['source']);bind(build/'heptatorch',native['native'])
    g.need(b['status']=='PASS_NATIVE_BUILD_ONLY' and b['functions']==2846 and b['units_planned']==55 and b['source_sha256']==native['source']['sha256'] and b['native_sha256']==native['native']['sha256'] and b['objects_reused'] is False and b['all_inputs_unchanged'] is True,'complete original image and cold predicates')
    before="dict(bytes=%d,sha256='%s')"%(wanted['old_report']['bytes'],wanted['old_report']['sha256'])
    after="dict(bytes=%d,sha256='%s')"%(actual_pin['bytes'],actual_pin['sha256'])
    template=raws['templates/'+a.variant+'.py'];g.need(template.count(before)==1,'one complete original report identity')
    derived=template.replace(before,after);g.need(derived.count(after)==1 and derived.replace(after,before)==template and g.nonmain(template)==g.nonmain(derived),'whole new report binding inverse; all replay functions unchanged')
    compile(derived,str(a.output/'pure.py'),'exec',dont_inherit=True)
    for path,w in inputs.items():g.need(g.same_pin(g.read(path),w),'all complete native derivation inputs unchanged')
    g.verify(a.source_index_sha256);g.need(AUDIT==dict(process_attempts=0,torch_import_attempts=0),'earliest no-process and no-Torch derivation')
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'pure.py').write_text(derived)
    record=dict(schema='heptatorch.complete2846-pure-exact-report-binding.v1',status='PASS_COMPLETE_SOURCE_AND_NEW_REPORT_BINDING_ONLY',variant=a.variant,source_gate=gate,basis=g.pin(template.encode()),derived=g.pin(derived.encode()),edits=[dict(before=before,after=after,count=1)],whole_inverse=True,all_nonmain_functions_byte_identical=True,original_native_report=actual_pin,original_archived_observer_modes=archived,whole_original_archive_manifest=g.pin(manifest_raw),inputs=inputs,audit=dict(AUDIT),native_or_Torch_executed=False,actual_pure_qualification=False)
    (a.output/'binding.json').write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
    g.need(g.read(a.output/'pure.py')==derived.encode(),'entire derived reader bytes on disk')
    print(json.dumps(dict(status=record['status'],variant=a.variant,derived=record['derived'],original_native_report=actual_pin)),flush=True)
if __name__=='__main__':main()
