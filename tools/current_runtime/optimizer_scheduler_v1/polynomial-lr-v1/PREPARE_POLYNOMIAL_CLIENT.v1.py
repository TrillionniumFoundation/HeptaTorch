#!/usr/bin/env python3
"""Append only PolynomialLR to the complete fixed D7 compatibility client."""
import argparse,ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path

MANIFEST=dict(bytes=3088,sha256='b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d')
OLD_ALL='__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR", "ConstantLR"]'
NEW_ALL='__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR", "ConstantLR", "PolynomialLR"]'
APPEND=r'''
class PolynomialLR(LRScheduler):
    """Polynomial factors evaluated by the native HIA scalar scheduler."""
    def __init__(self, optimizer, total_iters=5, power=1.0, last_epoch=-1):
        self.total_iters = total_iters
        self.power = power
        super().__init__(optimizer, last_epoch)

    def _native_polynomial(self, mode, pairs):
        epoch_word = _integer_word(self.last_epoch, "epoch")
        if type(self._step_count) is not int or not 0 <= self._step_count <= 0xffffffffffffffff:
            raise OverflowError("native PolynomialLR step count exceeds unsigned64 scope")
        power_kind, power_word = _scalar_word(self.power)
        iter_kind, iter_word = _scalar_word(self.total_iters)
        words = [len(pairs), power_kind, power_word, 1, 1, iter_kind]
        for current, base in pairs:
            ck, cw = _scalar_word(current)
            bk, bw = _scalar_word(base)
            words.extend((ck, cw, bk, bw))
        payload = Payload(struct.pack("<" + "Q" * len(words), *words), 8)
        session = self.optimizer._session
        if session is None:
            raise RuntimeError("PolynomialLR requires its optimizer's native session")
        with session._gate:
            rows = session.native.request([(61131, 3, mode, epoch_word, self._step_count,
                                            iter_word, int(bool(self._is_initial)), payload)])
        if len(rows) != 1 or rows[0].opcode != 61131 or rows[0].value != 3:
            raise ProtocolError("native PolynomialLR returned the wrong command or protocol version")
        raw = rows[0].payload
        if len(raw) < 32:
            raise ProtocolError("native PolynomialLR returned a truncated state")
        result_epoch, count, error, n = struct.unpack_from("<q3Q", raw)
        if error:
            if len(raw) != 32 or n != 0:
                raise ProtocolError("failed native PolynomialLR returned partial group results")
            if error == 7:
                raise ZeroDivisionError("float division by zero")
            if error == 8:
                raise ZeroDivisionError("division by zero")
            if error == 9:
                raise NotImplementedError("complex-valued PolynomialLR results are outside this native scalar profile")
            _semantic_error(error, mode)
        if n != len(pairs) or len(raw) != 32 + 16 * n:
            raise ProtocolError("native PolynomialLR returned an incomplete group population")
        if count != self._step_count or result_epoch != self.last_epoch:
            raise ProtocolError("native PolynomialLR unexpectedly changed scheduler counters")
        return [_decode_scalar(*struct.unpack_from("<2Q", raw, 32 + 16 * i)) for i in range(n)]

    def get_lr(self):
        if not self._get_lr_called_within_step:
            warnings.warn("To get the last learning rate computed by the scheduler, "
                          "please use `get_last_lr()`.", UserWarning, stacklevel=2)
        pairs = [(group["lr"], group["lr"]) for group in self.optimizer.param_groups]
        return self._native_polynomial(4, pairs)

    def _get_closed_form_lr(self):
        pairs = [(value, value) for value in self.base_lrs]
        return self._native_polynomial(5, pairs)
'''
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:need(f.write(b)==len(b),'whole client record')
    need(p.read_bytes()==b,'whole client readback');return pin(b)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in('client','manifest','output'):ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();need(not a.output.exists(),'fresh isolated client');a.output.mkdir(parents=True);cpu=time.process_time();wall=time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);need(os.nice(0)==19,'original source nice19')
    mr=a.manifest.read_bytes();need({k:pin(mr)[k]for k in MANIFEST}==MANIFEST,'complete original16 manifest');m=json.loads(mr);need(len(m)==16,'original16 population')
    actual={p.relative_to(a.client).as_posix()for p in a.client.rglob('*')if p.is_file()and '__pycache__'not in p.parts}
    need(actual==set(m),'complete source file membership');old={}
    for n,w in m.items():
        b=(a.client/n).read_bytes();need(pin(b)==w,'whole parent file '+n);old[n]=b
    name='optim/lr_scheduler.py';s=old[name].decode();need(s.count(OLD_ALL)==1 and '\nclass PolynomialLR('not in s,'old missing public class and exact export line')
    after=s.replace(OLD_ALL,NEW_ALL)+APPEND
    need(after[:-len(APPEND)].replace(NEW_ALL,OLD_ALL)==s,'complete module inverse')
    at,bt=ast.parse(after),ast.parse(s);before_defs={n.name:ast.get_source_segment(s,n)for n in bt.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))};after_defs={n.name:ast.get_source_segment(after,n)for n in at.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    need(set(after_defs)==set(before_defs)|{'PolynomialLR'}and all(after_defs[n]==v for n,v in before_defs.items()),'all original scheduler helpers/classes byte-exact')
    # Import only the compatibility objects; this deliberately starts no native session.
    sys.path.insert(0,str(a.client.parent));sys.dont_write_bytecode=True
    import heptatorch.optim.lr_scheduler as parent_scheduler
    try:getattr(parent_scheduler,'PolynomialLR');raise AssertionError('old class unexpectedly exists')
    except AttributeError as e:old_failure=dict(type=type(e).__name__,message=str(e),native_executed=False,ordinary_public_attribute_lookup=True)
    target=a.output/'client'/'heptatorch';new={}
    for n,b in old.items():
        v=after.encode()if n==name else b;ast.parse(v.decode(),filename=n);new[n]=put(target/n,v)
    need(sum(new[n]!=m[n]for n in m)==1,'only one whole client file changed')
    relation=dict(schema='heptatorch.polynomiallr.complete-client16-inverse.v1',parent_manifest=pin(mr),before=s,after=after,edits=[dict(before=OLD_ALL,after=NEW_ALL,occurrences=1),dict(appended=APPEND)],all_original_classes_and_functions_byte_exact=True,other15_files_byte_exact=True,all_optimizer_algorithms_unchanged=True,numerical_operations_are_HIA=True,old_public_failure=old_failure)
    rp=put(a.output/'COMPLETE_CLIENT_RELATION.json',enc(relation));mp=put(a.output/'CLIENT16_MANIFEST.json',enc(new));need(all((a.client/n).read_bytes()==b for n,b in old.items())and a.manifest.read_bytes()==mr,'complete old client remains immutable')
    report=dict(schema='heptatorch.polynomiallr.client16-preparation.v1',status='PASS_COMPLETE_CLIENT16_SOURCE_ONLY',native_executed=False,Torch_executed=False,client=str(target),manifest=mp,relation=rp,changed_file=dict(path=name,content=new[name]),old_public_failure=old_failure,old_definitions_unchanged=len(before_defs),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall)
    need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'original source resource bound');signal.alarm(0)
    put(a.output/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
