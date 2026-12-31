#!/usr/bin/env python3
"""Replay unchanged CI source/65/64 admission against complete captured bytes.

The locator maps original recorded paths to archive members by the captured
readback roots or exact full-content identity. It never fabricates the original
inode, directory, live process, or qualification.
"""
import argparse, hashlib, json, os, copy, ast
from pathlib import Path
import sys,time,types
from REPLAY975 import need,pin,parse,enc,load
HEAD='782ac5c3f5d5b5f9b42c038feceb9129a165d19e'
RUN='52883855869'

class Archive:
    def __init__(self,root,supplement=None):
        self.root=Path(root);self.by_pin={};self.inputs={};self.calls=[];self.missing=[]
        self.versions={};self.supplement=Path(supplement) if supplement else None
        self.native_root='/home/runner/work/_temp/heptatorch-current110-'+RUN+'-1'
        self.reference_root='/home/runner/work/_temp/heptatorch-original975-references-'+RUN+'-1'
        self.prefixes=[(self.native_root,self.root/'native/native-root'),
                       (self.reference_root,self.root/'reference/references'),
                       ('/home/runner/work/_temp/heptatorch-independent-environment-'+RUN+'-1',self.root/'reference')]
        for role in ('native','reference'):
            rows=[parse(x) for x in (self.root/(role+'-COMPLETE_MEMBERS.jsonl')).read_bytes().splitlines()]
            for r in rows:
                name=r.get('name',r.get('path'));need(name is not None,'inventory name')
                self.by_pin.setdefault((r['bytes'],r['sha256']),[]).append(self.root/role/name)
        if self.supplement and self.supplement.exists():
            for p in self.supplement.rglob('*'):
                if p.is_file():r=pin(p.read_bytes());self.by_pin.setdefault((r['bytes'],r['sha256']),[]).append(p)
    def take(self,row):
        need(type(row)is dict and set(row)=={'path','bytes','sha256'},'one full original pin')
        path=row['path'];need(Path(path).is_absolute() and '..' not in Path(path).parts,'canonical recorded path')
        candidates=[];method=None
        for prefix,local in self.prefixes:
            if path.startswith(prefix+'/'):
                p=local/path[len(prefix)+1:]
                if p.is_file():candidates=[p];method='captured_root_mapping';break
        if not candidates:
            candidates=self.by_pin.get((row['bytes'],row['sha256']),[])
            method='whole_identity_archive_alias'
        if not candidates:
            self.missing.append(row);raise FileNotFoundError(json.dumps(row,sort_keys=True))
        p=candidates[0];s=p.stat();version=tuple(getattr(s,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid'))
        need(not p.is_symlink() and s.st_nlink==1,'ordinary archive member')
        raw=p.read_bytes();e=p.stat();after=tuple(getattr(e,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid'))
        need(version==after and pin(raw)=={k:row[k] for k in ('bytes','sha256')},'whole stable archive value equals original pin')
        need(path not in self.inputs or self.inputs[path]['recorded']==row,'single recorded input identity')
        self.inputs[path]=dict(recorded=row,archive_member=str(p),locator_kind=method,
                              current_local_version=list(version),historical_version_synthesized=False)
        need(str(p) not in self.versions or self.versions[str(p)]==version,'all archive input versions unchanged')
        self.versions[str(p)]=version;self.calls.append(path);return raw


def audit(root,supplement=None):
    root=Path(root);cmp=root/'native/native-root/native975/ready/comparison';a=Archive(root,supplement)
    expected=parse((cmp/'EXPECTED_SOURCE.json').read_bytes());binding=expected['ci_binding']
    need(binding['head']==HEAD,'exact successful CI head')
    raw=(cmp/'CI_ADMISSION.py').read_bytes()
    need(pin(raw)==dict(bytes=34307,sha256='350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0'),'fixed unchanged admission body')
    g=dict(__name__='archive_original_ci_admission',__file__=str(cmp/'CI_ADMISSION.py'),
           need=need,pin=pin,enc=enc,parse=parse,Path=Path)
    exec(compile(raw,str(cmp/'CI_ADMISSION.py'),'exec',dont_inherit=True,optimize=0),g)
    lock,actual=binding['source_lock'],binding['actual_lock']
    result=g['api_verify_ci_endpoint'](a.take,lock,actual)
    recorded=parse((root/'native/native-root/native975/ready/COMPLETE_BINDING.json').read_bytes())['complete_current_source65_machine']
    need(result==recorded,'entire unchanged admission result equals live CI')
    projection=parse(a.take(binding['source_projection']))
    need(projection['copied_source_root']==binding['copied_source_root'],'complete original current110 copy root')
    index=parse(a.take(actual['source_index']))
    for group,prefix in [('source82','source82'),('client14','client14'),('canonical_client14','canonical-client14')]:
        for name,row in index[group].items():
            new=dict(path=str(Path(binding['copied_source_root'])/prefix/name),**{k:row[k] for k in ('bytes','sha256')})
            need(a.take(row)==a.take(new),'every current110 source/client copy byte identical')
    authority=load(cmp/'CI_NATIVE975_AUTHORITY.py','archive975_complete_authority')
    A=types.SimpleNamespace(**g)
    cold=parse(a.take(actual['cold_report']));build=parse(a.take(actual['build']))
    profile=parse(a.take(lock['canonical_profile']))
    source_rows,tool_rows,builder_relation=authority.execution_source_maps(actual,cold,build,profile,index,a.take)
    header,helpers=authority.complete_header(A,actual,cold,build,profile,a.take)
    original_preflight=parse((root/'native/native-root/native975/COMPLETE_ORIGINAL_GENERIC_PREFLIGHT.json').read_bytes())
    full_relation=original_preflight['complete_current_source65_machine_relation']
    need(header==full_relation['complete_current_header_relation'] and helpers==full_relation['original_complete_header_helpers']
         and builder_relation==full_relation['complete_builder_relation'],'entire original header HIA VM and builder relation reexecuted')
    repo=root/'reference/references/reference-binding/reference-inputs/repository'
    compat=repo/'tests/integrated_compat_r53_v1'
    common=load(compat/'common.py','archive975_generic_common')
    old_common=sys.modules.get('common');sys.modules['common']=common
    try:verifier=load(compat/'verify.py','archive975_generic_verifier')
    finally:
        if old_common is None:sys.modules.pop('common',None)
        else:sys.modules['common']=old_common
    strict=load(cmp/'adapters.py','archive975_generic_strict')
    old=load(cmp/'CURRENT_NATIVE_AUTHORITY.py','archive975_generic_old_authority')
    frozen_raw=(compat/'FROZEN_INPUTS.json').read_bytes();frozen=parse(frozen_raw)
    original_verifier=(compat/'verify.py').read_bytes()
    derived,new_frozen,relation=authority.derive_ci_build(strict,old,verifier,original_verifier,frozen,frozen_raw,source_rows,tool_rows)
    need(relation==full_relation['complete_original_generic_build_derivation'],'every complete original generic derivation byte equals recorded relation')
    replay_common=types.SimpleNamespace(**vars(common))
    def generic_bytes(path):
        path=str(path);need(path in a.inputs,('generic read has exact prior admission row',path))
        return a.take(a.inputs[path]['recorded'])
    replay_common.file_pin=lambda path:pin(generic_bytes(path))
    replay_common.read=lambda path:parse(generic_bytes(path))
    candidate_recorded=Path(binding['copied_source_root']);candidate_local=root/'native/native-root/native975/ready/candidate'
    def source_tree(candidate,expected):
        need(candidate==candidate_recorded,'explicit archived copied candidate locator')
        return common.source_tree(candidate_local,expected)
    replay_common.source_tree=source_tree
    namespace=dict(derived.__globals__);namespace['C']=replay_common
    generic=types.FunctionType(derived.__code__,namespace,derived.__name__,derived.__defaults__,derived.__closure__)
    need(generic.__code__ is derived.__code__ and all(namespace[k] is v for k,v in derived.__globals__.items() if k!='C'),
         'all original generic code and non-IO globals unchanged')
    original_result=generic(candidate_recorded,Path(binding['source_projection']['path']),binding['source_projection']['sha256'],
        Path(actual['native']['path']),actual['native']['sha256'],Path(actual['build']['path']),new_frozen)
    need(original_result=={k:v for k,v in original_preflight.items() if k not in ('actual_supervised_original65','complete_current_source65_machine_relation')},
         'entire original generic build return equals actual native preflight')
    for row in list(a.inputs.values()):a.take(row['recorded'])
    return dict(schema='heptatorch.native975.archive-ci-admission.v1',
        status='PASS_COMPLETE_UNCHANGED_CURRENT110_65_64_STACK_LINK_IMAGE_AND_CLIENT_ARCHIVE_REPLAY',
        head=HEAD,run_id=RUN,whole_original_admission=pin(raw),complete_actual_result=result,complete_generic_build_result=original_result,
        complete_header_result=header,whole_generic_derivation=relation,
        input_archive_bindings=a.inputs,complete_reads=len(a.calls),
        original_source_and_all64_object_decoders_reexecuted=True,full_current110_copy_equal=True,
        full_SOURCE_admission=None,full3043_admission=None,new_native_execution=False,
        recorded_physical_versions_not_substituted_with_current_versions=True)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',required=True);ap.add_argument('--output',required=True);ap.add_argument('--supplement');args=ap.parse_args()
    sys.dont_write_bytecode=True;started=time.monotonic();active=[True];blocked=[]
    def guard(e,a):
        if not active[0]:return
        bad=e in ('subprocess.Popen','os.fork','os.system','os.posix_spawn','os.posix_spawnp') or e.startswith('socket.connect') or e.startswith('os.exec')
        if e=='open':
            p,m,f=a;bad|=isinstance(f,int) and bool(f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND));bad|=isinstance(m,str) and any(x in m for x in 'wax+')
        bad|=e=='import' and (a[0]=='torch' or str(a[0]).startswith('torch.'))
        bad|=e in ('os.remove','os.rmdir','os.mkdir','os.rename','os.link','os.symlink','os.chmod','os.utime')
        if bad:blocked.append(e);raise PermissionError(('archive forbidden effect',e))
    sys.addaudithook(guard)
    try:r=audit(args.root,args.supplement)
    finally:active[0]=False
    need(not blocked,'zero forbidden effects');r.update(elapsed_seconds=time.monotonic()-started,forbidden_effect_attempts=blocked)
    Path(args.output).write_bytes(enc(r));print(json.dumps({'status':r['status'],'inputs':len(r['input_archive_bindings']),'reads':r['complete_reads'],'elapsed_seconds':r['elapsed_seconds']}))
if __name__=='__main__':main()
