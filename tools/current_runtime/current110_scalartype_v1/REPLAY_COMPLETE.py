"""Replay every original ScalarType/reference/Owner predicate after a new CI observation.

This is an observation readback. Registry qualification is left open until the
resulting immutable evidence is frozen into a separately registered profile.
"""
import argparse, ast, copy, hashlib, importlib.util, json, os, stat, traceback, types
from pathlib import Path

def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,v):
    b=enc(v)
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'complete replay output readback');return {'path':str(p),**pin(b)}
def load(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def replay(prepared,output):
    here=Path(__file__).resolve().parent;prepared=Path(prepared).resolve(strict=True);output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    original=(here/'ORIGINAL_R53_VERIFIER.py').read_bytes()
    need(pin(original)=={'bytes':116572,'sha256':'9a15aee9371521337ae540b2efc848c1b1188eefdb5f7dfa7466933435356cf6'},'complete unchanged source-owned R53 verifier')
    V=load(here/'ORIGINAL_R53_VERIFIER.py','_current110_scalartype_original_readback')
    A=load(here/'ADMISSION.py','_current110_scalartype_complete_actual_admission')
    request=V.strict_json((prepared/'NATIVE_REQUEST.json').read_bytes());config=request['config'];root=Path(request['output'])
    native=V.strict_json((root/'actual/report.json').read_bytes())
    admitted=A.admit(Path(config['paired']))
    reference=(prepared/'reference.zip').read_bytes();bundle=V.Bundle([V.Archive(reference,V.LOCKS['reference'],True)])
    versions={}
    def physical(path,wanted=None):
        path=Path(path);need(path.is_absolute() and path.resolve(strict=True)==path,'ordinary complete readback input')
        before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'regular single-link whole input')
        raw=path.read_bytes();after=path.lstat();fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
        before_v=tuple(getattr(before,n) for n in fields);need(before_v==tuple(getattr(after,n) for n in fields),'whole input unchanged while read')
        if wanted is not None:need(pin(raw)=={k:wanted[k] for k in ('bytes','sha256')},'entire pinned readback input')
        name=str(path);need(name not in bundle.files or bundle.files[name][0]==raw,'same complete physical/reference path bytes')
        need(name not in versions or versions[name]==before_v,'same immutable physical input version')
        bundle.files[name]=(raw,stat.S_IMODE(before.st_mode));versions[name]=before_v;return raw
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(),'no symlink in actual observation capture')
        if path.is_file():physical(path)
    for directory in (Path(request['observer']),Path(request['original_observer']),Path(config['owner_root'])):
        for path in sorted(directory.rglob('*')):
            need(not path.is_symlink(),'ordinary complete observer/Owner source tree')
            if path.is_file():physical(path)
    actual_inputs=V.strict_json(physical(root/'actual/inputs.json',native['inputs']))
    for collection in (actual_inputs,admitted['inputs']):
        for name,wanted in collection.items():physical(name,wanted)
    for row in request['inputs']:physical(row['path'],row)
    for path in (prepared/'COMMAND_ARGUMENT_WHOLE_INVERSE.json',prepared/'OBSERVER_BINDING_WHOLE_INVERSE.json'):physical(path)
    # Derive only the two whole-function count bindings. Every original case,
    # refusal, semantic join, exception inverse, and Owner predicate is retained.
    tree=ast.parse(original);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='check_behaviour')
    before=ast.get_source_segment(original.decode(),node)+'\n'
    need(before.count('4463')==2,'exact original two full-source count guards/record fields')
    after=before.replace('4463','4470')
    need(after.replace('4470','4463')==before,'whole original behaviour checker inverse')
    exec(compile(after,str(here/'REPLAY_COMPLETE.py')+':source-owned-current110-count-binding','exec',dont_inherit=True,optimize=0),V.__dict__)
    V.Q_LOCK=copy.deepcopy(V.Q_LOCK)
    V.Q_LOCK.update(native_root=str(root),native_source=request['observer'],native_report=pin(physical(root/'actual/report.json')),native_config=config)
    V.LOCKS=dict(V.LOCKS);V.LOCKS.update(native=config['native'],source=config['source'])
    provenance=V.check_reference_provenance(bundle)
    behaviour=V.check_behaviour(bundle,admitted)
    owners=V.check_complete_owner_replay(bundle,native)
    need(behaviour['matrix_cases']==4608 and behaviour['reference_calls']==16554 and behaviour['differences']==0
         and sum(x['frames'] for x in owners)==4961 and sum(x['Owner_endpoints'] for x in owners)==9922,'complete original observations/reference/Owner population')
    generated=[]
    for name,raw in sorted(bundle.generated.items()):
        path=output/('original-'+Path(name).name)
        with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
        generated.append({'original_in_memory_path':name,'path':str(path),**pin(raw)})
    inverse=save(output/'BEHAVIOUR_CHECKER_WHOLE_INVERSE.json',{'before':dict(**pin(before.encode()),utf8=before),'after':dict(**pin(after.encode()),utf8=after),
                 'changed_literals':{'4463':4470},'original_full_predicates_retained':True,'all_original_refusals_retained':True})
    for name,before_v in versions.items():
        p=Path(name);s=p.lstat();need(tuple(getattr(s,n) for n in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))==before_v,'all full readback input versions unchanged')
        need(p.read_bytes()==bundle.files[name][0],'all full readback input bytes unchanged')
    report={'schema':'heptatorch.current110.scalartype.complete-original-replay.v1','status':'PASS_COMPLETE_CURRENT110_NATIVE_ORACLE_OWNER_READBACK',
            'source':config['source'],'native':config['native'],'functions':4470,'reference_provenance':provenance,
            'original_complete_behaviour':behaviour,'original_complete_Owner_replay':owners,'cold_pair':admitted,
            'behaviour_source_whole_inverse':inverse,'generated_original_results':generated,'complete_reads':bundle.reads,
            'all_input_versions_and_bytes_unchanged':True,'new_reference_execution':False,
            'registry_qualification':None,'full_SOURCE_admission':None,'whole_pytorch_rewrite_complete':False}
    return save(output/'REPORT.json',report)

if __name__=='__main__':
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--prepared',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    try:row=replay(a.prepared,a.output);print(json.dumps({'status':'PASS_COMPLETE_CURRENT110_NATIVE_ORACLE_OWNER_READBACK','report':row},sort_keys=True))
    except BaseException:
        root=Path(a.output);root.mkdir(parents=True,exist_ok=True);save(root/'FAILURE.json',{'status':'FAIL_COMPLETE_CURRENT110_READBACK','traceback':traceback.format_exc(),'registry_qualification':None});raise
