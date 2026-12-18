"""Actual small filesystem controls for the recorded-profile source selector.

Only the unchanged profile module's Inputs reader is used. No admit_pair,
binding reader, cold process, HIA, native code or Torch is invoked.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types

def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def record(path):
    a=path.lstat();raw=path.read_bytes();b=path.lstat()
    fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    need(tuple(getattr(a,k) for k in fields)==tuple(getattr(b,k) for k in fields),'stable test source')
    return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(b.st_mode),
                physical_identity={k:getattr(b,k) for k in fields})
def module(path,raw,role):
    result=types.ModuleType(role);result.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)
    path.chmod(0o644);need(path.read_bytes()==raw,'whole test output')

def run(root,output):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,'isolated ordinary Python controls')
    root=root.resolve(strict=True);need(not output.exists(),'fresh controls output')
    output.mkdir(parents=True)
    package=root/'repository/tools/current_runtime/f64_factory3485_noalias_materializer_v1'
    source_paths=[Path(__file__).resolve(),root/'generate.py',root/'generate-v2.py',root/'basis/profile.py',
                  root/'source-generation-v2/inverse.json',
                  *[root/'basis'/n for n in ('prepare_execution.py','derive.py','context.py',
                                            'profile_interface.py','fixed-inputs.json')],
                  *[package/n for n in ('profile_origin.py','prepare_execution.py','derive.py',
                                        'basis/profile-origin-c1ec/prepare_execution.py',
                                        'basis/profile-origin-c1ec/derive.py')]]
    reader_root=root/'repository/tools/current_runtime/portable_f64_factory3485_noalias_pair_v2'
    source_paths.extend(sorted(reader_root.iterdir()))
    source_paths.extend(sorted((package/'basis/isolated-profile-ae240').iterdir()))
    source_paths.extend([package/'generator_bridge.py',package/'profile_interface.py'])
    before={str(p):record(p) for p in source_paths}
    bootraw=(root/'basis/profile.py').read_bytes()
    need(len(bootraw)==31627 and sha(bootraw)=='8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607','whole fixed actual isolated profile source')
    boot=module(root/'basis/profile.py',bootraw,'control_fixed_profile_inputs')
    bridge=module(package/'profile_origin.py',(package/'profile_origin.py').read_bytes(),'control_actual_origin_bridge')
    old=(root/'basis/prepare_execution.py').read_bytes()
    derived,inverse=bridge.transform_prepare(old)
    need(derived==(package/'prepare_execution.py').read_bytes(),'actual whole forward')
    need(inverse==json.loads((root/'source-generation-v2/inverse.json').read_bytes())['prepare'],'actual full inverse report')
    original_deriver=(root/'basis/derive.py').read_bytes()
    current_deriver=(package/'derive.py').read_bytes()
    plan=json.loads((root/'source-generation-v2/inverse.json').read_bytes())['generator']
    need(not (set(plan['changed_definitions']) & set(plan['unchanged_complete_definitions'])),
         'changed and unchanged complete definition names are disjoint')
    restored=current_deriver
    for r in reversed(plan['edits']):
        offset=r['offset'];a,b=r['before'].encode(),r['after'].encode()
        need(restored[offset:offset+len(b)]==b,'complete generator reverse range')
        restored=restored[:offset]+a+restored[offset+len(b):]
    need(restored==original_deriver,'actual generator whole inverse')
    for p in source_paths:
        if p.suffix=='.py':compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
    original_ast=ast.parse(old);actual_ast=ast.parse(derived)
    def definitions(data):
        text=data.decode()
        return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
    od,nd=definitions(old),definitions(derived)
    need(od.keys()==nd.keys() and [n for n in od if od[n]!=nd[n]]==['prepare'],'every other preparation function unchanged')
    body=nd['prepare']
    need(body.index('materializer_sources =')<body.index('origin_bridge.select_profile(')
         <body.index('profile, replay = profile_module.admit_pair(')
         <body.index('need(profile == prior_profile'),'exact producer selection/replay order')
    need('for dependency in materializer_sources:\n        relative = Path(dependency).resolve(strict=True).relative_to(ROOT).as_posix()' in body,
         'copy loop still consumes only captured integration-root paths')
    cases=[]
    positive={'distinct-original-and-integration','same-original-and-integration',
              'unrelated-identical-source-not-selected'}
    names=[
        *sorted(positive),
        'missing-origin-role','ambiguous-origin-role','missing-admission-record',
        'admission-record-different-inode','wrong-profile-implementation',
        'wrong-expected-profile','wrong-record-source-hash','wrong-record-length',
        'missing-physical-field','boolean-physical-field','boolean-length',
        'relative-origin-path','noncanonical-origin-path','origin-symlink',
        'origin-hardlink','origin-replaced-same-bytes','origin-mode-changed',
        'origin-mtime-changed','origin-bytes-changed','copy-bytes-changed',
        'copy-raw-argument-altered','copy-hardlink','wrong-admission-status',
        'numerical-qualification-true','loader-wrong-module-location',
        *['copy-reader-missing-'+n for n in bridge.PAIR_PINS],
        'missing-reader-original-record','missing-reader-admission-record',
        'reader-original-identity-changed','reader-original-bytes-changed',
        'reader-copy-bytes-changed','reader-copy-mode-changed',
        'reader-copy-hardlink','reader-origin-hardlink','reader-record-boolean-size',
    ]
    for index,name in enumerate(names):
        directory=output/'cases'/('%02d-%s'%(index,name))
        a=directory/'original'/bridge.PROFILE_RELATIVE
        b=directory/'integration'/bridge.PROFILE_RELATIVE
        save(a,bootraw);save(b,bootraw)
        baseline=boot.Inputs();baseline.bind(a,bridge.PROFILE_SHA256)
        r=copy.deepcopy(baseline.records[str(a)])
        receipt=dict(schema='heptatorch.final3485.actual-two-cold-admission.v1',
                     status='PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY',
                     numerical_qualification_transferred=False,
                     profile=dict(profile_implementation_sha256=bridge.PROFILE_SHA256,
                                  complete_physical_input_records={str(a):copy.deepcopy(r)}),
                     inputs={str(a):copy.deepcopy(r)})
        original_readers=directory/'original'/bridge.PAIR_RELATIVE
        copied_readers=directory/'integration'/bridge.PAIR_RELATIVE
        for relative,pin in bridge.PAIR_PINS.items():
            raw=(reader_root/relative).read_bytes()
            need(len(raw)==pin['bytes'] and sha(raw)==pin['sha256'],'whole fixed reader fixture input')
            save(original_readers/relative,raw);save(copied_readers/relative,raw)
            baseline.record(original_readers/relative,pin)
            row=copy.deepcopy(baseline.records[str(original_readers/relative)])
            receipt['profile']['complete_physical_input_records'][str(original_readers/relative)]=row
            receipt['inputs'][str(original_readers/relative)]=copy.deepcopy(row)
        # This is explicitly a projection for a source-selector control, not a
        # claimed actual admission; select_profile cannot execute/admit a pair.
        original_projection=encoded(receipt)
        want=bridge.PROFILE_SHA256;copied_raw=bootraw;copied_path=b;wrong_loader=False
        mapping=receipt['profile']['complete_physical_input_records']
        if name=='same-original-and-integration':copied_path=a
        elif name=='unrelated-identical-source-not-selected':
            other=directory/'unrelated.py';save(other,bootraw)
            baseline.bind(other,bridge.PROFILE_SHA256)
            mapping[str(other)]=copy.deepcopy(baseline.records[str(other)])
            receipt['inputs'][str(other)]=copy.deepcopy(mapping[str(other)])
        elif name=='missing-origin-role':mapping.clear()
        elif name=='ambiguous-origin-role':
            mapping[str(b)]=copy.deepcopy(r);receipt['inputs'][str(b)]=copy.deepcopy(r)
        elif name=='missing-admission-record':receipt['inputs'].clear()
        elif name=='admission-record-different-inode':receipt['inputs'][str(a)]['physical_identity']['st_ino']+=1
        elif name=='wrong-profile-implementation':receipt['profile']['profile_implementation_sha256']='0'*64
        elif name=='wrong-expected-profile':want='0'*64
        elif name=='wrong-record-source-hash':mapping[str(a)]['sha256']='0'*64
        elif name=='wrong-record-length':mapping[str(a)]['bytes']+=1
        elif name=='missing-physical-field':del mapping[str(a)]['physical_identity']['st_ctime_ns']
        elif name=='boolean-physical-field':mapping[str(a)]['physical_identity']['st_nlink']=True
        elif name=='boolean-length':mapping[str(a)]['bytes']=True
        elif name=='relative-origin-path':
            mapping.pop(str(a));mapping[bridge.PROFILE_RELATIVE]=copy.deepcopy(r)
        elif name=='noncanonical-origin-path':
            spelling=str(directory/'other'/'..'/'original'/bridge.PROFILE_RELATIVE)
            (directory/'other').mkdir();mapping.pop(str(a));mapping[spelling]=copy.deepcopy(r);receipt['inputs'][spelling]=copy.deepcopy(r)
        elif name=='origin-symlink':
            other=directory/'linked-original.py';a.rename(other);a.symlink_to(other)
        elif name=='origin-hardlink':os.link(a,directory/'original-hardlink.py')
        elif name=='origin-replaced-same-bytes':
            oldino=a.stat().st_ino;a.unlink();save(a,bootraw)
            need(a.stat().st_ino!=oldino,'actual distinct replacement inode')
        elif name=='origin-mode-changed':a.chmod(0o600)
        elif name=='origin-mtime-changed':
            s=a.stat();os.utime(a,ns=(s.st_atime_ns,s.st_mtime_ns+1000000))
        elif name=='origin-bytes-changed':a.write_bytes(bootraw.replace(b'Bind final3485',b'Find final3485',1))
        elif name=='copy-bytes-changed':b.write_bytes(bootraw+b'\n')
        elif name=='copy-raw-argument-altered':copied_raw=bootraw+b'\n'
        elif name=='copy-hardlink':os.link(b,directory/'copy-hardlink.py')
        elif name=='wrong-admission-status':receipt['status']='FAIL'
        elif name=='numerical-qualification-true':receipt['numerical_qualification_transferred']=True
        elif name=='loader-wrong-module-location':wrong_loader=True
        elif name.startswith('copy-reader-missing-'):
            (copied_readers/name.removeprefix('copy-reader-missing-')).unlink()
        elif name=='missing-reader-original-record':del mapping[str(original_readers/'read_pair.py')]
        elif name=='missing-reader-admission-record':del receipt['inputs'][str(original_readers/'read_pair.py')]
        elif name=='reader-original-identity-changed':
            mapping[str(original_readers/'read_pair.py')]['physical_identity']['st_ino']+=1
            receipt['inputs'][str(original_readers/'read_pair.py')]=copy.deepcopy(mapping[str(original_readers/'read_pair.py')])
        elif name=='reader-original-bytes-changed':
            p=original_readers/'read_pair.py';p.write_bytes(p.read_bytes()+b'\n')
        elif name=='reader-copy-bytes-changed':
            p=copied_readers/'read_pair.py';p.write_bytes(p.read_bytes()+b'\n')
        elif name=='reader-copy-mode-changed':(copied_readers/'read_pair.py').chmod(0o600)
        elif name=='reader-copy-hardlink':os.link(copied_readers/'read_pair.py',directory/'reader-copy-hardlink.py')
        elif name=='reader-origin-hardlink':os.link(original_readers/'read_pair.py',directory/'reader-origin-hardlink.py')
        elif name=='reader-record-boolean-size':
            mapping[str(original_readers/'read_pair.py')]['bytes']=True
            receipt['inputs'][str(original_readers/'read_pair.py')]=copy.deepcopy(mapping[str(original_readers/'read_pair.py')])
        before_receipt=encoded(receipt);loaded=[]
        def loader(path,raw,role):
            loaded.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw)))
            return module((b if wrong_loader else path),raw,role)
        started=time.monotonic()
        rejected=None
        try:
            selected,proof=bridge.select_profile(receipt,copied_path,copied_raw,boot.Inputs(),loader,
                                                 expected_profile_sha256=want)
        except Exception as error:
            rejected=dict(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        if name in positive:
            need(rejected is None,('positive rejected',name,rejected))
            need(Path(selected.__file__)==a and len(loaded)==1 and loaded[0]['path']==str(a),
                 'actual original location loaded')
            need(proof['actual_cold_profile_admitted'] is False
                 and proof['original_admit_pair_execution_required'] is True
                 and proof['original_complete_profile_and_replay_hash_comparisons_required'] is True,
                 'source-only result cannot substitute actual replay')
            need(len(proof['complete_isolated_reader_sources'])==6
                 and proof['isolated_reader_executed'] is False,
                 'all six complete copied readers are inputs, not executed qualifications')
            row=dict(name=name,expected='accept-selector-only',status='ACCEPTED_SOURCE_SELECTOR_ONLY',
                     loaded=loaded,proof=proof)
        else:
            need(rejected is not None,'negative accepted '+name)
            need(not loaded or name=='loader-wrong-module-location','invalid physical producer must not load')
            row=dict(name=name,expected='reject-selector',status='REJECTED_AS_REQUIRED',
                     loaded=loaded,**rejected)
        need(encoded(receipt)==before_receipt,'input receipt was not rewritten')
        row['seconds']=time.monotonic()-started
        save(directory/'control.json',encoded(row));cases.append(row)
    after={str(p):record(p) for p in source_paths}
    need(after==before,'all actual producer/source inputs physically unchanged')
    result=dict(
        schema='heptatorch.E48.materializer.profile-origin.controls.v1',
        status='PASS_RECORDED_PROFILE_ORIGIN_SOURCE_AND_FILESYSTEM_CONTROLS_ONLY',
        input_count=len(before),inputs_before=before,inputs_after=after,
        python=dict(version=sys.version,executable=sys.executable),
        complete_original_c1ec_prepare_inverse=inverse,
        complete_original_c1ec_generator_inverse=plan,
        retained_original_control_names=names[:28],
        added_complete_reader_source_controls=names[28:],
        positive_controls=len(positive),negative_controls=len(names)-len(positive),cases=cases,
        synthetic_selector_projection_only=True,
        unchanged_actual_profile_Inputs_used=True,
        original_admit_pair_invoked=False,
        any_binding_reader_invoked=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        original206_materialized=False,original221_inputs_materialized=False,
        original33_source_gates_passed=False,full_original35_qualified=False,
    )
    save(output/'report.json',encoded(result))
    print(json.dumps({k:result[k] for k in ('status','positive_controls','negative_controls','input_count')},sort_keys=True),flush=True)

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.root,a.output)
if __name__=='__main__':main()
