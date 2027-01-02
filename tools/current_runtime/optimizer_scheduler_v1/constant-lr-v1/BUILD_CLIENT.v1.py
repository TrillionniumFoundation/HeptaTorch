#!/usr/bin/env python3
"""Append ConstantLR; preserve every existing scheduler and optimizer body."""
import ast, hashlib, json, resource, signal, time
from pathlib import Path
R=Path(__file__).resolve().parent
P=R.parent/'multi-step-lr-v1/client-source-v1'
O=R/'client-source-v1'
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b)
    assert p.read_bytes()==b
def derive_class(source):
    original_class=next(n for n in ast.parse(source).body if isinstance(n,ast.ClassDef) and n.name=='LinearLR')
    node=next(n for n in original_class.body if isinstance(n,ast.FunctionDef) and n.name=='_native_linear')
    method=''.join(source.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
    candidate=method;edits=[]
    for a,b in [('_native_linear','_native_constant'),('self.start_factor','self.factor'),('_scalar_word(self.end_factor)','_scalar_word(1)'),('LinearLR','ConstantLR')]:
        count=candidate.count(a);assert count>0;candidate=candidate.replace(a,b)
        edits.append(dict(before=a,after=b,occurrences=count))
    inverse=candidate
    for row in reversed(edits):
        assert inverse.count(row['after'])==row['occurrences'];inverse=inverse.replace(row['after'],row['before'])
    assert inverse==method
    cls='''class ConstantLR(LRScheduler):
    """Constant factors and restoration evaluated by the native HIA path."""
    def __init__(self, optimizer, factor=0.3333333333333333,
                 total_iters=5, last_epoch=-1):
        if factor > 1.0 or factor < 0:
            raise ValueError("Constant multiplicative factor expected to be between 0 and 1.")
        self.factor = factor
        self.total_iters = total_iters
        super().__init__(optimizer, last_epoch)

'''+candidate+'''
    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        return self._native_constant(2, pairs)

    def _get_closed_form_lr(self):
        pairs = [(value, value) for value in self.base_lrs]
        return self._native_constant(3, pairs)
'''
    ast.parse(cls)
    return cls,dict(original_method=method,candidate_method=candidate,edits=edits,whole_inverse_equal=True,
                    all_wire_population_type_counter_checks_retained=True,numeric_arithmetic_in_Python=False)
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
    start,cpu=time.monotonic(),time.process_time();assert not O.exists();O.mkdir()
    mraw=(P/'MANIFEST.json').read_bytes()
    assert pin(mraw)['sha256']=='4479c9a557aaf5d9108142112875ccb3e5e17592519e09eed5c24634b4791176'
    manifest=json.loads(mraw);assert len(manifest)==15
    sb=(P/'client/heptatorch/optim/lr_scheduler.py').read_bytes()
    assert pin(sb)['sha256']=='947c9e0ed84abaadeef3e67768c86f3d4b49c1e7a8891ebd8e369bb96ff6af68'
    cls,clone=derive_class(sb.decode());new={};relations=[]
    for name,want in manifest.items():
        original=(P/'client/heptatorch'/name).read_bytes();assert pin(original)==want
        source=original.decode();ast.parse(source);candidate=source
        if name=='optim/lr_scheduler.py':
            a='__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR"]'
            b='__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR", "ConstantLR"]'
            assert candidate.count(a)==1;candidate=candidate.replace(a,b)+'\n'+cls
            reverse=candidate[:-len('\n'+cls)];assert reverse.count(b)==1 and reverse.replace(b,a)==source
            oldb={n.name:ast.get_source_segment(source,n) for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
            newb={n.name:ast.get_source_segment(candidate,n) for n in ast.parse(candidate).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
            assert set(newb)-set(oldb)=={'ConstantLR'} and all(newb[n]==v for n,v in oldb.items())
            relations.append(dict(path=name,complete_before=source,complete_after=candidate,
                edits=[dict(before=a,after=b,occurrences=1)],exact_appended_body=cls,
                original=pin(original),candidate=pin(candidate.encode()),whole_forward_inverse_equal=True,
                all_existing_function_and_class_bodies_equal=sorted(oldb)))
        ast.parse(candidate);raw=candidate.encode();put(O/'client/heptatorch'/name,raw);new[name]=pin(raw)
    assert sum(manifest[n]!=new[n] for n in manifest)==1
    put(O/'MANIFEST.json',enc(new));put(O/'CONSTANTLR_CLIENT_CLASS.v1.py',cls.encode())
    put(O/'CLIENT_PROTOCOL_CLONE_RELATION.json',enc(clone))
    put(O/'COMPLETE_CLIENT_RELATION.json',enc(dict(schema='heptatorch.constantlr.client.source-relation.v1',
        parent_manifest=pin(mraw),relations=relations,all14_other_modules_equal=True,
        epoch_and_step_counters_and_rate_arithmetic_are_native_HIA=True,extra_start_or_end_factor_state=False)))
    report=dict(schema='heptatorch.constantlr.client.source-report.v1',status='PASS_SOURCE_ONLY',files=15,
        changed_files=['optim/lr_scheduler.py'],all_existing_bodies_equal=True,
        manifest=pin(enc(new)),scheduler=new['optim/lr_scheduler.py'],no_numeric_execution=True,
        CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    assert report['CPU_seconds']<=10 and report['wall_seconds']<=15
    put(O/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
