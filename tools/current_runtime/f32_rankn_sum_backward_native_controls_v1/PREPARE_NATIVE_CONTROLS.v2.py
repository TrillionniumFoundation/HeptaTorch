#!/usr/bin/env python3
"""Freeze native backward12 controls and full source relationships; do not run applications."""
import argparse,ast,hashlib,json,resource,signal,time
from pathlib import Path
R=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:need(f.write(b)==len(b),'whole create-only output')
    need(p.read_bytes()==b,'whole output readback')
def one(s,b,a):
    need(s.count(b)==1,'one complete source anchor');v=s.replace(b,a);need(v.count(a)==1 and v.replace(a,b)==s,'whole source inverse');return v
def function(s,name):
    nodes=[n for n in ast.walk(ast.parse(s))if isinstance(n,ast.FunctionDef)and n.name==name]
    need(len(nodes)==1,'unique complete function '+name);return nodes[0]
def dump(n):return ast.dump(n,include_attributes=False)
def observations(s):
    f=function(s,'observe');dicts=[n for n in ast.walk(f)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='dict'and {'label','base','input','output'}<={k.arg for k in n.keywords}]
    need(len(dicts)==1,'one whole observation object');return {k.arg:k.value for k in dicts[0].keywords}
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
    wall=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True,exist_ok=False)
    outer_raw=(R/'RUN_REFERENCE_BACKWARD12_ONCE.v1.py').read_bytes()
    need(pin(outer_raw)['sha256']=='359304b9fceab0076af194ccb7b994b40028e1e77f8d10f2764463413ea3c61f','complete original reference outer')
    outer=outer_raw.decode();edits=[]
    for old,new in [('One fixed lawful rank-N backward reference under the unchanged original v3 supervisor.','One fixed lawful rank-N backward native cohort under the unchanged original v3 supervisor.'),
        ('heptatorch.f32-rankn-sum-backward.reference-request.v1','heptatorch.f32-rankn-sum-backward.native-request.v1'),
        ("need(q['kind']=='reference','new distinct execution role')","need(q['kind']=='candidate-native','new distinct execution role')")]:
        outer=one(outer,old,new);edits.append(dict(before=old,after=new))
    reverse=outer
    for e in reversed(edits):reverse=one(reverse,e['after'],e['before'])
    need(reverse.encode()==outer_raw,'whole exact original outer restored')
    ast.parse(outer);compile(outer,'RUN_NATIVE_BACKWARD12_ONCE.v1.py','exec')
    put(a.output/'RUN_NATIVE_BACKWARD12_ONCE.v1.py',outer.encode())
    worker=(R/'CHECK_NATIVE_BACKWARD12.v1.py').read_bytes();reference=(R/'CHECK_REFERENCE_BACKWARD12.v1.py').read_bytes()
    need(pin(reference)['git_blob_sha']=='2b571e8bda12564628dbdb4661b91dcb297e567c','complete fixed reference observer')
    ast.parse(worker);compile(worker,str(R/'CHECK_NATIVE_BACKWARD12.v1.py'),'exec')
    old_fields=observations(reference.decode());new_fields=observations(worker.decode())
    need(old_fields.keys()==new_fields.keys(),'all reference observation names retained')
    class NativeObservation(ast.NodeTransformer):
        def visit_Call(self,n):
            n=self.generic_visit(n)
            if isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and n.func.value.id=='C'and n.func.attr=='snapshot':
                need(len(n.args)in(3,4)and isinstance(n.args[0],ast.Name)and n.args[0].id=='torch'
                    and isinstance(n.args[2],ast.Constant)and n.args[2].value is False,'exact original Torch observer call')
                n.args[0]=ast.Constant(value=None);n.args[2]=ast.Constant(value=True)
            return n
    field_proofs={}
    for name,node in old_fields.items():
        if name=='input_and_base_share_storage':
            expected=ast.parse('x.untyped_storage()._cdata == base.untyped_storage()._cdata',mode='eval').body
            actual=ast.parse('x.metadata().storage_id == base.metadata().storage_id',mode='eval').body
            need(dump(node)==dump(expected)and dump(new_fields[name])==dump(actual),'same public storage-alias observation')
            field_proofs[name]='public storage identity comparison, one declared provider substitution'
        else:
            changed=NativeObservation().visit(node)
            need(dump(changed)==dump(new_fields[name]),'whole original observed value '+name)
            field_proofs[name]='identical complete expression after only Torch/native snapshot provider substitution'
    def public_actions(s):
        f=function(s,'run_case');out=[]
        for n in ast.walk(f):
            if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='observe':out.append(('observe',dump(n)))
            elif isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and isinstance(n.func.value,ast.Name)and n.func.value.id=='y'and n.func.attr=='backward':out.append(('backward',dump(n)))
        return out
    need(public_actions(reference.decode())==public_actions(worker.decode()),'same four phases and exact two backward arguments')
    originals=[('SUM_COMMON.py',R/'SUM_COMMON.py','262d9fe64d3b5815987c9bd599d1363f89cee555f3e144d19dcf1aabd403e74c'),
        ('PROC_EXIT_PIPE_SUPERVISOR.v3.py',R/'PROC_EXIT_PIPE_SUPERVISOR.v3.py','26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'),
        ('PROC_EXIT_NATIVE_HELPERS.v2.py',R.parent/'application-controls-exact-v2/PROC_EXIT_NATIVE_HELPERS.v2.py','1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'),
        ('PLAN_BACKWARD12.v1.json',R/'PLAN_BACKWARD12.v1.json','54b751392dd34dd5ef70ade1141e4a13d7865e33faa8b2db5496093049b42196'),
        ('FIXED_REFERENCE12_REPORT.json',R/'reference12-v1/result/REPORT.json','74cfe0c86d55e562992d3c323a1ae7a2fc99f8ae7c9b3c048e0e7191ddecad46')]
    exact=[]
    for name,p,sha in originals:
        b=p.read_bytes();need(pin(b)['sha256']==sha,'whole immutable dependency '+name);put(a.output/name,b);exact.append(dict(name=name,content=pin(b)))
    put(a.output/'CHECK_NATIVE_BACKWARD12.v1.py',worker)
    relation=dict(schema='heptatorch.rankn-sum-backward.complete-native-controls.v1',
        outer_before=outer_raw.decode(),outer_after=outer,outer_before_pin=pin(outer_raw),outer_after_pin=pin(outer.encode()),outer_edits=edits,
        complete_outer_inverse=True,reference_worker=reference.decode(),reference_worker_pin=pin(reference),native_worker=worker.decode(),native_worker_pin=pin(worker),
        original_inference_worker=(R.parent/'application-controls-exact-v2/CHECK_RANKN_SUM12.v1.py').read_text(),
        observation_fields=field_proofs,reference_phase_and_backward_call_AST_equal=True,original_dependencies=exact,
        numerical_comparator_and_snapshot_whole_unchanged=True,original90CPU120worker150outer2GiB=True,
        actual_image_not_yet_bound=True,backward_native_executed=False,Torch_executed=False,
        scope='Template for the e985 source candidate. Final composed source/profile/client/image identities require a separately frozen exact derivation before application. No numerical or case change is authorized by that derivation.')
    put(a.output/'COMPLETE_CONTROL_RELATION.json',enc(relation))
    report=dict(status='PASS_NATIVE_CONTROL_AST_FULL_RELATIONS_ONLY',native_executed=False,Torch_executed=False,source_VM_executed=False,
        complete_observation_fields=len(field_proofs),cases=12,stages=48,whole_reference=exact[-1]['content'],
        controls={p.name:pin(p.read_bytes())for p in sorted(a.output.iterdir())if p.is_file()},
        CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall)
    need(report['CPU_seconds']<=10 and report['wall_seconds']<=15,'unchanged preparation bounds');signal.alarm(0)
    put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report[k]for k in('status','complete_observation_fields','CPU_seconds','wall_seconds')}))
if __name__=='__main__':main()
