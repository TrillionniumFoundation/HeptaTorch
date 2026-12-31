"""Derive only fresh output location and report versions from exact model v3."""
from pathlib import Path
import ast,hashlib,json,os

ROOT=Path(__file__).resolve().parent
PREVIOUS=Path('/workspace/heptatorch-root-capacity-souget-physical-cache-v1')
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'complete create-only derived file readback')
def main():
    old=(PREVIOUS/'CHECK_PHYSICAL_CACHE_V3.py').read_bytes()
    need(pin(old)==dict(bytes=27176,sha256='4cce1799b92f9f42133e1ecfd6e72336c0f1679befa3a9da33ad763cee1b8587'),'complete fixed model v3 controller')
    changes=[
        ("/dev/shm/heptatorch-root-capacity-souget-physical-cache-v1/model-v3","/dev/shm/heptatorch-root-capacity-souget-physical-cache-recovery-v2/model-v4"),
        ('heptatorch.view-sync-physical-cursor.complete-source-model-proof.v3','heptatorch.view-sync-physical-cursor.complete-source-model-proof.v4'),
        ('heptatorch.view-sync-physical-cursor.actual-complete-source-model.v3','heptatorch.view-sync-physical-cursor.actual-complete-source-model.v4'),
        ('PHYSICAL_CACHE_MODEL_V3_REPORT.json','PHYSICAL_CACHE_MODEL_V4_REPORT.json')]
    new=old
    for a,b in changes:
        need(new.count(a.encode())==1 and b.encode()not in new,'unique complete literal substitution')
        new=new.replace(a.encode(),b.encode(),1)
    reverse=new
    for a,b in reversed(changes):
        need(reverse.count(b.encode())==1,'unique complete inverse substitution');reverse=reverse.replace(b.encode(),a.encode(),1)
    need(reverse==old,'entire original controller byte inverse')
    before=ast.parse(old);after=ast.parse(new)
    class Normalize(ast.NodeTransformer):
        def visit_Constant(self,node):
            if isinstance(node.value,str):
                for a,b in changes:
                    if node.value==b:node.value=a
            return node
    need(ast.dump(before,include_attributes=False)==ast.dump(Normalize().visit(after),include_attributes=False),'complete AST differs only in four declared metadata literals')
    preserved=[]
    for name in ('CANONICAL_FUNCTION_INVERSE.json','CANDIDATE.hepta'):
        original=(PREVIOUS/name).read_bytes();current=(ROOT/name).read_bytes();need(original==current,'complete candidate and derivation input unchanged')
        preserved.append(dict(name=name,**pin(current),whole_byte_equality=True))
    result=dict(schema='heptatorch.physical-cursor-model-v4.complete-controller-inverse.v1',before=dict(path=str(PREVIOUS/'CHECK_PHYSICAL_CACHE_V3.py'),**pin(old),whole_utf8=old.decode()),after=dict(path=str(ROOT/'CHECK_PHYSICAL_CACHE_V4.py'),**pin(new),whole_utf8=new.decode()),changes=[dict(before=a,after=b)for a,b in changes],full_reverse_byte_equality=True,complete_normalized_AST_equal=True,root_resolution=dict(expression='Path(__file__).resolve().parent',previous=str(PREVIOUS),current=str(ROOT)),preserved_inputs=preserved,original_cases=289,original_fault_mutants=10,original_cpu_seconds=60,original_wall_seconds=90,original_address_space_bytes=1<<30,outer_seconds=100,actual_model_execution_performed=False,reason='Recover reset temporary proof with a fresh output identity; model semantics and all fault witnesses remain byte-identical after the four metadata substitutions.')
    put(ROOT/'CHECK_PHYSICAL_CACHE_V4.py',new);put(ROOT/'MODEL_V4_COMPLETE_CONTROLLER_INVERSE.json',enc(result))
    print(json.dumps(dict(status='PASS_COMPLETE_V3_TO_V4_METADATA_ONLY_INVERSE',controller=pin(new),original_cases=289,original_fault_mutants=10),sort_keys=True))
if __name__=='__main__':main()
