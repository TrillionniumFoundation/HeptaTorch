#!/usr/bin/env python3
"""Create a finite independent source checkout; never execute native or Torch code."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
PLAN = HERE/'stage-files.json'
CONTRACT = HERE/'source-contract2077.json'

def need(ok,message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def unique(pairs):
    result={}
    for k,v in pairs:
        need(k not in result,'duplicate source member: '+k)
        result[k]=v
    return result

def read(path,expected=None):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary source input')
    raw=path.read_bytes();after=path.lstat()
    sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(sig(before)==sig(after) and len(raw)==before.st_size,'whole stable source input')
    if expected is not None:
        need(pin(raw)=={k:expected[k]for k in ('bytes','sha256','git_blob_sha1')},
             'complete exact source: '+str(path))
    return raw

def write_new(path,raw,mode):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,mode)
    with os.fdopen(fd,'wb')as stream:
        os.fchmod(stream.fileno(),mode);stream.write(raw);stream.flush()
    st=path.lstat()
    need(st.st_nlink==1 and stat.S_IMODE(st.st_mode)==mode and read(path)==raw,'whole fresh source write')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repository',type=Path,required=True)
    p.add_argument('--stage',type=Path,required=True)
    p.add_argument('--expected-plan-sha256',required=True)
    p.add_argument('--expected-contract-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--verify-only',action='store_true')
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2]==(3,12),'isolated CPython3.12 with full predicates')
    repository=args.repository.resolve(strict=True)
    need(repository==HERE.parents[2] and not repository.is_symlink(),'canonical original source checkout')
    stage=Path(os.path.abspath(args.stage))
    need(stage.parent.resolve(strict=True)==stage.parent and not stage.is_relative_to(repository)
         and not repository.is_relative_to(stage),'independent canonical staging parent')
    plan_raw=read(PLAN);contract_raw=read(CONTRACT)
    need(hashlib.sha256(plan_raw).hexdigest()==args.expected_plan_sha256
         and hashlib.sha256(contract_raw).hexdigest()==args.expected_contract_sha256,
         'externally fixed complete plan and contract')
    plan=json.loads(plan_raw,object_pairs_hook=unique)
    contract=json.loads(contract_raw,object_pairs_hook=unique)
    need(plan['schema']=='heptatorch.f64-view2077.exact-stage-plan.v1'
         and plan['contract']==pin(contract_raw)
         and set(plan['files'])==set(contract['files']),'exact finite source population')
    derivation_raw=read(repository/plan['whole_module_inverse']['source'],plan['whole_module_inverse']['identity'])
    derivation=json.loads(derivation_raw,object_pairs_hook=unique)
    for relative,row in derivation['files'].items():
        before=read(repository/relative,row['before']).decode('utf-8')
        need(before==row['before_text'],'whole original predecessor module')
        after=row['after_text']
        need(pin(after.encode())==row['after'],'whole successor module identity')
        reconstructed=after
        for edit in reversed(row['edits']):
            need(reconstructed.count(edit['after'])==1,'single exact whole-module inverse')
            reconstructed=reconstructed.replace(edit['after'],edit['before'])
        need(reconstructed==before and row['whole_inverse_exact']is True,'entire original module recovered')
        need(plan['files'][relative]['identity']==row['after'],'staging uses the exact derived module')
    if args.verify_only:
        need(stage.is_dir() and stage.resolve(strict=True)==stage and not stage.is_symlink(),
             'existing independent source checkout')
    else:
        need(not stage.exists() and not stage.is_symlink(),'new staging namespace is absent')
        stage.mkdir(mode=0o700)
    observed={};parsed=[]
    for relative,row in sorted(plan['files'].items()):
        need(not Path(relative).is_absolute() and '..'not in Path(relative).parts,
             'finite relative destination path')
        origin=repository/row['source']
        need(origin.resolve(strict=True)==origin and origin.is_relative_to(repository),
             'canonical complete declared original source')
        raw=read(origin,row['identity'])
        expected=contract['files'][relative]
        need(row['identity']=={k:expected[k]for k in ('bytes','sha256','git_blob_sha1')},
             'contract and plan whole identity')
        target=stage/relative
        if not args.verify_only:write_new(target,raw,expected['mode'])
        need(target.resolve(strict=True)==target and read(target,row['identity'])==raw
             and target.lstat().st_nlink==1 and stat.S_IMODE(target.stat().st_mode)==expected['mode'],
             'complete staged source and original single-link mode')
        if relative.endswith('.py'):
            ast.parse(raw,filename=str(target));compile(raw,str(target),'exec',dont_inherit=True,optimize=0)
            parsed.append(relative)
        observed[relative]=dict(row['identity'],mode=expected['mode'])
    target=stage/'tests/f64_view/source-contract2077.json'
    if not args.verify_only:write_new(target,contract_raw,0o644)
    need(read(target)==contract_raw and stat.S_IMODE(target.stat().st_mode)==0o644
         and target.lstat().st_nlink==1,'exact externally bound staged contract')
    # Builds and independent reference installation live in separate known areas.
    declared=set(plan['files'])|{'tests/f64_view/source-contract2077.json'}
    need(all((stage/name).is_file()for name in declared),'every declared stage source remains present')
    if not args.verify_only:
        actual={path.relative_to(stage).as_posix()for path in stage.rglob('*')if not path.is_dir()}
        need(actual==declared,'entire fresh checkout contains exactly the frozen source set')
    result=dict(schema='heptatorch.f64-view2077.staged-sources.v1',status='PASS_SOURCE_ONLY_STAGING',
        repository=str(repository),stage=str(stage),verify_only=args.verify_only,
        plan=pin(plan_raw),contract=pin(contract_raw),files=observed,python_ast_files=parsed,
        historical_source_modules_recovered=len(derivation['files']),
        native_executed=False,Torch_executed=False,historical_qualification_transferred=False)
    write_new(args.output,(json.dumps(result,sort_keys=True,indent=2)+'\n').encode(),0o600)
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0

if __name__=='__main__':
    raise SystemExit(main())
