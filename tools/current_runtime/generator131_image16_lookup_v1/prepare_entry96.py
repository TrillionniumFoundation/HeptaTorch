#!/usr/bin/env python3
"""Prepare the exact original entry59 and dispatcher37 programs for fixed2831.

Only executable identities, the complete object census, and the existing
Tensor observer's profile are adapted. Original numeric/exception/exit tests,
Owner predicates, transport implementation, and process deadlines are kept.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

SOURCE='b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'
IMAGE='adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'
LINKER='02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33'
COMPILER='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
RUNTIME='083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89'
LEGACY='c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb'
MANIFEST='e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f'
OWNER='c39600e7c37dea390f88cf9e74d86dfa924301456e0f32e127d82c98ad6778b0'
ABI='6bfd8a8bd62e76ad68c42dd525214d88833b5af45fe52593c50f5b319cbabc10'

def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    path.write_bytes(raw);return identity(raw)
def derive(raw,edits):
    original=raw;rows=[]
    for old,new,count in edits:
        old,new=old.encode(),new.encode()
        need(raw.count(old)==count and new not in raw,'unique declared source adaptation')
        raw=raw.replace(old,new)
        rows.append(dict(original=old.decode(),replacement=new.decode(),occurrences=count))
    restored=raw
    for row in reversed(rows):
        old,new=row['original'].encode(),row['replacement'].encode()
        need(restored.count(new)==row['occurrences'],'exact inverse adaptation count')
        restored=restored.replace(new,old)
    need(restored==original,'whole original source byte inverse')
    compile(raw,'prepared-source','exec')
    return raw,dict(original=identity(original),derived=identity(raw),changes=rows,complete_byte_inverse=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ['original-source','cold','production-cold','stack-build','runtime-linker','legacy-linker','abi-reader','profiles','output']:
        ap.add_argument('--'+name,type=Path,required=True)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'Python -I -S -B')
    output=args.output.absolute();need(output.resolve()==output,'canonical new output')
    output.mkdir(parents=True,exist_ok=False);active=output/'active-source';active.mkdir()
    report=dict(schema='heptatorch.generator131-image16.entry96-source.v1',status='FAIL_SOURCE_PREPARATION',
                inputs={},adaptations={},active_files={},actual_native_processes=0,Torch_executed=False,
                original131_qualification=False,original35_qualification=False,numerical_qualification_transferred=False)
    def bind(path,pin=None):
        path=Path(path).absolute();need(path.resolve(strict=True)==path,'canonical nonsymlink original')
        before=path.lstat();raw=path.read_bytes();after=path.lstat()
        need(stat.S_ISREG(before.st_mode) and all(getattr(before,k)==getattr(after,k) for k in
             ['st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns']),'complete stable source')
        row=dict(**identity(raw),mode=stat.S_IMODE(after.st_mode))
        need(pin is None or row['sha256']==pin,'original fixed source: '+str(path))
        need(report['inputs'].setdefault(str(path),row)==row,'original input unchanged')
        return raw
    bind(Path(__file__))
    manifest=json.loads(bind(args.original_source/'package-manifest.json',MANIFEST))
    need(len(manifest['files'])==manifest['file_count']==62,'complete original Generator source census')
    original_files={}
    for name,row in manifest['files'].items():
        raw=bind(args.original_source/name,row['sha256'])
        need(dict(**identity(raw),mode=stat.S_IMODE((args.original_source/name).stat().st_mode))==row,
             'original file bytes and mode')
        original_files[name]=raw
    actual={p.relative_to(args.original_source).as_posix() for p in args.original_source.rglob('*') if p.is_file()}
    need(actual==set(manifest['files'])|{'package-manifest.json'},'all original files, no undeclared additions')
    abi_raw=bind(args.abi_reader,ABI);spec=importlib.util.spec_from_file_location('entry96_base_abi',args.abi_reader)
    abi=importlib.util.module_from_spec(spec);exec(compile(abi_raw,str(args.abi_reader),'exec'),abi.__dict__)
    base=abi.audit(args.cold)
    need(base['native']['sha256']==IMAGE and base['source']['sha256']==SOURCE
         and base['objects_count']==54 and base['relocations_recomputed']==25737,'complete fixed production object binding')
    save(output/'base-entry-abi.json',base)
    for path,row in base['inputs_before'].items():bind(path,row['sha256'])
    profiles=json.loads(bind(args.profiles,'5639671b0622b236e5826cd931b1cc735487d132814358b8515584b1846d0b2e'))
    need(profiles['schema']=='heptatorch.family-watchpoint.profile-bundle.v1' and len(profiles['profiles'])==3,
         'previously independently admitted complete three-image profiles')
    changed={
      'admission.py':[
       ('24011e3c861e3b0e77c6a25c07116375cded2225c1f05f42cd84aa1e4a139215',SOURCE,1),
       ('52e89b1cb6f4b859d3c9c2f5b528c8c22ddd983e21990a4a4dd5357625c3aba2',IMAGE,1),
       ('761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e',LINKER,1),
       ('aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16',LEGACY,1),
       ('0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7',RUNTIME,1)],
      'test_entry.py':[
       ('0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7',RUNTIME,1),
       ('aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16',LEGACY,1)],
      'processes.py':[
       ('len(self.objects)==14','len(self.objects)==54',1),
       ('full14 actual objects required','full54 actual objects required',1),
       ('current14_object_','current54_object_',2)],
    }
    for name in ['admission.py','test_entry.py','processes.py','observe.py','controls.py','run.py','client.py','probe.hia']:
        raw=original_files[name]
        if name in changed:
            raw,proof=derive(raw,changed[name]);report['adaptations'][name]=proof
            if name in ('admission.py','test_entry.py'):
                before=[ast.dump(n,include_attributes=False) for n in ast.parse(original_files[name]).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
                after=[ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
                need(before==after,'all original function/class bodies unchanged: '+name)
        else:report['adaptations'][name]=dict(original=identity(raw),derived=identity(raw),whole_file_unchanged=True)
        (active/name).write_bytes(raw);(active/name).chmod(manifest['files'][name]['mode'])
    owner_original=original_files['frozen/owner_integral.py'];need(identity(owner_original)['sha256']==OWNER,'full original 84Q observer')
    owner,proof=derive(owner_original,[('HTSINT01','HTSINT02',2),('HTOSIN01','HTOSIN02',2),
      ('functions == 699','functions == 2831',1),
      ('sum-integral-source01-UNBOUND-699','generator2831-dispatch-UNBOUND',1),
      ('sum-integral-source01-%d-preserved47-48','generator%d-dispatch-full-tensor-owner',1),
      ('heptatorch.sum-integral-owner-source01.v1','heptatorch.generator2831-dispatch-tensor-owner.v1',1)])
    proof.update(all_original_84Q_and_eight_table_predicates_retained=True,
                 original_supported_dtype_rank_private_owner_limits_unchanged=True,
                 scope='the original Generator37 simple Tensor cases, not arbitrary new2831 domains')
    report['adaptations']['tensor_owner.py']=proof
    (active/'tensor_owner.py').write_bytes(owner)
    stack=output/'stack-build/native';stack.mkdir(parents=True)
    for name,source,pin in [('stack-module-compiler',args.stack_build/'native/stack-module-compiler',COMPILER),
                           ('stack-linker-runtime',args.runtime_linker,RUNTIME),('stack-linker-session',args.legacy_linker,LEGACY)]:
        raw=bind(source,pin);(stack/name).write_bytes(raw);(stack/name).chmod(0o700)
    bind(args.cold/'native/toolchain/stack-linker-session','63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')
    production=abi.audit(args.production_cold)
    need(production['native']==base['native'] and production['source']==base['source']
         and production['objects_count']==54 and production['relocations_recomputed']==25737,
         'entire new production image and unchanged complete source/object/relocation binding')
    save(output/'production-entry-abi.json',production)
    for path,row in production['inputs_before'].items():bind(path,row['sha256'])
    new_build=json.loads(bind(args.production_cold/'native/build.json'))
    new_link=json.loads(bind(args.production_cold/'production-link.json'))
    need(new_build['schema']=='heptatorch.generator131-image16.new-link-record.v1'
         and new_build['status']=='PASS_NEW_54_OBJECT_LINK_ONLY'
         and new_build['linker_sha256']==LINKER and new_build['native_sha256']==IMAGE
         and new_build['actual_compile_processes']==0 and new_build['reused_original_objects']==54
         and new_build['actual_native_link_processes']==1
         and new_build['complete_cold_build_qualified'] is False,
         'explicit one new link of the original objects, no cold-build qualification transfer')
    need(new_link['status']=='PASS_NEW_FIXED2831_LINK_AND_COMPLETE_ENTRY_ABI'
         and new_link['all_original_inputs_unchanged']
         and new_link['actual_native_link_processes']==1
         and len(new_link['processes'])==1,'complete real new production link record')
    process=new_link['processes'][0]
    need(process['started'] and process['actual_executable_observed']
         and process['tool']['sha256']==LINKER and process['exit_code']==0
         and not process['timed_out'] and process['stdout_EOF'] and process['stderr_EOF']
         and process['stdout']['sha256']==IMAGE and process['stderr']['bytes']==0
         and process['deadline_seconds']==30 and process['elapsed_seconds']<=30,
         'real exact production output under the original deadline')
    bind(args.production_cold/'native/toolchain/stack-linker-session',LINKER)
    for path in sorted(active.rglob('*')):
        if path.is_file():report['active_files'][str(path.relative_to(output))]=dict(**identity(path.read_bytes()),mode=stat.S_IMODE(path.stat().st_mode))
    for path in sorted(stack.iterdir()):report['active_files'][str(path.relative_to(output))]=dict(**identity(path.read_bytes()),mode=stat.S_IMODE(path.stat().st_mode))
    for path,row in list(report['inputs'].items()):bind(path,row['sha256'])
    report.update(status='PASS_COMPLETE_SOURCE_INVERSES_PREPARED_NOT_RUN',original_payload_files=62,
        original_case_population=dict(entry59=59,dispatch37=37,original_tool_and_probe_processes=102,
                                      original_session_processes=8,matched_image_processes=86),
        cold=str(args.cold.resolve()),production_cold=str(args.production_cold.resolve()),
        abi_reader=str(args.abi_reader.resolve()),profiles=str(args.profiles.resolve()),
        complete_inputs_unchanged=True,original_native_timeouts_seconds=30,
        all_original_numeric_exception_and_exit_assertions_preserved=True,
        original_cold_admit_function_reused_as_new_qualification=False)
    save(output/'source-admission.json',report)
    print(json.dumps({k:report[k] for k in ['status','original_case_population','original_payload_files']},sort_keys=True))

if __name__=='__main__':main()
