"""Source-only modular audit proof driver; never grants source33 admission."""
from pathlib import Path
import argparse, gzip, hashlib, json, sys, time, types, traceback

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    for k in ('basis','actual','previous','canonical','output'):
        ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--stage',default='audit')
    ap.add_argument('--modules',type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    inputs={}
    def read(p,pin=None):
        p=Path(p).absolute();s=p.stat();b=p.read_bytes();t=p.stat()
        assert (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns)
        assert pin is None or sha(b)==pin
        row=dict(bytes=len(b),sha256=sha(b),mode=t.st_mode&511)
        assert str(p)not in inputs or inputs[str(p)]==row
        inputs[str(p)]=row;return b
    def load(p,name):
        raw=read(p);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
        exec(compile(raw,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
    read(Path(__file__))
    api=load(a.basis/'api.py','audit_order_original_api');M,C,G,contents=api.load(read)
    actual=read(a.actual,'0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3')
    previous=read(a.previous,'8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2')
    canonical=read(a.canonical,'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')
    A,O,H=map(C.functions,(actual,previous,canonical));base=Path(__file__).parent/'source-v3'
    P=load(base/'ssa_paths.py','audit_order_typed_paths')
    private=load(base/'private_lookup_ng.py','audit_order_private')
    started=time.monotonic();ok=False
    try:
        if a.stage=='audit':
            E=load(base/'phase_effects.py','audit_order_effects')
            Q=load(base/'phase_bundle.py','audit_order_phase_bundle')
            T=load(base/'audit_transition.py','audit_order_transition')
            K=load(base/'audit_composition.py','audit_order_composition')
            V=load(base/'version_link_ng.py','audit_order_version_link')
            S=load(a.modules/'scan_postconditions_ng.py','audit_order_scan_postconditions')
            N=load(a.modules/'predicates_ng.py','audit_order_current_predicates')
            stages={}
            def stage(name,fn):
                value=fn();raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
                data=gzip.compress(raw,mtime=0);path=a.output/(name+'.json.gz');path.write_bytes(data)
                assert gzip.decompress(path.read_bytes())==raw
                stages[name]=dict(path=path.name,bytes=len(data),sha256=sha(data),original_bytes=len(raw),original_sha256=sha(raw),status=value['status'])
                return value
            private_proof=stage('private',lambda:private.prove(A,H,G,P))
            phases=stage('phases',lambda:Q.prove(A,H,G,P,E))
            version=stage('version',lambda:V.prove(A,P,G))
            predicates=stage('current-predicates',lambda:N.prove(A,O,H,G,M,S))
            transition=stage('transition',lambda:T.prove(A,O,H,G,C,M,contents,predicates))
            composition=stage('composition',lambda:K.prove(A,O,G,C,P,phases))
            proof=dict(status='PASS_CONDITIONAL_AUDIT_SUCCESSOR_LEMMAS',stages=stages,source33_qualified=False,native_executed=False,whole_global_owner_population_and_trap_prerequisites_pending=True)
        else:raise ValueError('unknown explicit stage '+a.stage)
        raw=(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode();compressed=gzip.compress(raw,mtime=0)
        (a.output/'proof.json.gz').write_bytes(compressed)
        assert gzip.decompress((a.output/'proof.json.gz').read_bytes())==raw
        artifact=dict(path='proof.json.gz',bytes=len(compressed),sha256=sha(compressed),original_bytes=len(raw),original_sha256=sha(raw))
        ok=True
    except BaseException as e:
        (a.output/'failure.json').write_text(json.dumps(dict(error=repr(e),traceback=traceback.format_exc()),sort_keys=True,indent=2)+'\n')
        artifact=dict(path='failure.json',bytes=(a.output/'failure.json').stat().st_size,sha256=sha((a.output/'failure.json').read_bytes()))
        traceback.print_exc()
    for path,pin in list(inputs.items()):read(path,pin['sha256'])
    report=dict(schema='heptatorch.ng-audit-modular-execution.v1',stage=a.stage,status='COMPLETE_CONDITIONAL_SOURCE_LEMMA' if ok else 'FAILED',elapsed_seconds=time.monotonic()-started,artifact=artifact,inputs=inputs,inputs_unchanged=True,native_executed=False,source33_qualified=False,original_guard_budget_unchanged=True)
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items()if k!='inputs'},sort_keys=True),flush=True)
    assert ok,'source lemma failed; complete failure retained'

if __name__=='__main__':main()
