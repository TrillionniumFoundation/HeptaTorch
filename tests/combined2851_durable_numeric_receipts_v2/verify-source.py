#!/usr/bin/env python3
"""Admit every frozen source and complete whole-source inverse without processes."""
import sys
AUDIT=dict(process_attempts=0,torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','pty.spawn') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1;raise RuntimeError('source admission cannot start processes')
    if event=='import' and args and (str(args[0])=='torch' or str(args[0]).startswith('torch.')):
        AUDIT['torch_import_attempts']+=1;raise RuntimeError('source admission cannot import Torch')
sys.addaudithook(audit)
import argparse,ast,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,'ordinary full source')
    b=p.read_bytes();z=p.lstat();need(all(getattr(s,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete source');return b
def function(raw,name):
    t=ast.parse(raw);nodes=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name==name];need(len(nodes)==1,'one entire function '+name)
    return ast.get_source_segment(raw,nodes[0])
def verify(expected):
    index_raw=read(HERE/'source-index.json');need(pin(index_raw)['sha256']==expected,'complete caller-frozen source index')
    index=json.loads(index_raw);paths={p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}
    need(paths==set(index['files'])|{'source-index.json'},'all and only entire frozen source population')
    raws={}
    for name,w in index['files'].items():
        p=HERE/name;b=read(p);need(pin(b)==w,'whole source '+name);raws[name]=b.decode()
        if name.endswith('.py'):compile(b,str(p),'exec',dont_inherit=True)
    j=json.loads(raws['whole-source-inverses.json'])
    for rec in j['inverses']:
        base=raws[rec['basis']];derived=raws[rec['derived']]
        need(pin(base.encode())=={k:rec['basis_pin'][k] for k in ('bytes','sha256')} and pin(derived.encode())=={k:rec['derived_pin'][k] for k in ('bytes','sha256')},'entire before/after source pins')
        forward=base
        for e in rec['edits']:
            need(forward.count(e['before'])==e['count'],'exact original context');forward=forward.replace(e['before'],e['after'])
        need(forward==derived,'every derived source byte explained')
        reverse=derived
        for e in reversed(rec['edits']):
            need(reverse.count(e['after'])==e['count'],'exact reverse context');reverse=reverse.replace(e['after'],e['before'])
        need(reverse==base and rec['whole_inverse'] is True,'every original source byte restored')
    old=raws['basis-original146/lowrank-source/probe.py'];new=raws['expanded94/probe.py']
    need(function(old,'case').replace('def case(', 'def original94_case(',1)==function(new,'original94_case'),'entire original94 case unchanged under name alias')
    need(raws['expanded94/ad-lifecycle.py']==raws['basis-f64ad48/native48.py'],'entire original AD48 observer unchanged for exact two')
    for name in ('literals','execute','independent','expect','same_public'):
        need(function(raws['native-ad48/native48.py'],name)==function(raws['basis-f64ad48/native48.py'],name),'whole original native48 function '+name)
    plan=json.loads(raws['original94/cases.json']);bounded=json.loads(raws['expanded94/bounded-ad-case2.json'])
    names=('reject-F64-grad-left','reject-F64-grad-right')
    need(bounded['cases']==[x for x in plan['cases'] if x['name'] in names] and len(bounded['cases'])==2 and len(plan['cases'])==94,'exact original94 literals unchanged')
    need(raws['expanded94/cases.json']==raws['original94/cases.json']==raws['basis-original146/lowrank-source/cases.json'],'full literal plan byte identity')
    need(raws['pure52/pure.py']==raws['basis-original146/pure52-source/pure.py'],'whole original pure52 body')
    ni=json.loads(raws['native-ad48-index.json'])
    need(set(ni['files'])=={p[len('native-ad48/'):] for p in paths if p.startswith('native-ad48/')} and len(ni['files'])==10,'exact new nativeAD48 ten sources')
    for name,w in ni['files'].items():need(pin(raws['native-ad48/'+name].encode())==w,'all nativeAD48 source index pins')
    ri=json.loads(raws['rankn52/source-index.json'])
    need(set(ri['files'])=={p[len('rankn52/'):] for p in paths if p.startswith('rankn52/') and p!='rankn52/source-index.json'},'all rankn52 source census')
    for name,w in ri['files'].items():need(pin(raws['rankn52/'+name].encode())==w,'all rankn52 source index pins')
    need(AUDIT==dict(process_attempts=0,torch_import_attempts=0),'zero-process source admission')
    for name,w in index['files'].items():need(pin(read(HERE/name))==w,'all entire sources unchanged')
    return dict(status='PASS_ALL_FROZEN_COMBINED2851_NATIVE_REGRESSION_SOURCES_AND_WHOLE_INVERSES',files=len(paths),source_index=pin(index_raw),whole_inverses=len(j['inverses']),original94_literals=94,unchanged_old92_case=True,bounded_new_AD_cases=2,original52=52,original_AD48=48,audit=dict(AUDIT),native_or_Torch_executed=False,numerical_qualification_transferred=False)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual -I -S -B')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=verify(a.source_index_sha256)
    with a.output.open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
