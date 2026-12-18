"""Bind the unchanged complete mapper to all actual shared-Version build bytes."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'repository/tools/current_runtime/family_entry_abi_sub3398_shared_r153_v1'
OLD=Path('/workspace/scratch/26f138161a0c/heptatorch-owner148-recovery-r151/family-proof/repository/tools/current_runtime/family_entry_abi_sub3398_r153_v1/inspect_actual_abi.py')
PRODUCTS=Path('/dev/shm/heptatorch-ng6-sub3398-shared-r153-cold-v2/native-first-products.json')
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    old_raw=OLD.read_bytes();need(pin(old_raw)==dict(bytes=18878,sha256='dc62bd0f5f9c4db5762df5c3306439235ca2d70a6826a23141033d6ef35304d5'),'complete previous mapper')
    products_raw=PRODUCTS.read_bytes();need(pin(products_raw)==dict(bytes=14229,sha256='9c185378e43de075e01430efe388ee64fc2d442811a02097d93ab0cd8637f10e'),'complete actual94 products inventory')
    products=json.loads(products_raw);old=old_raw.decode();tree=ast.parse(old)
    assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PINS' for t in n.targets))
    prior_pins=ast.literal_eval(assignment.value);before=ast.get_source_segment(old,assignment)
    need(len(prior_pins)==59 and all(n in products for n in prior_pins),'entire59 actual source/object/native inputs')
    expected_names={n for n in products if n.endswith('.hepta') or n.endswith('.o') or n=='heptatorch'}
    need(expected_names==set(prior_pins)|{'runtime.hepta'},'exact59 mapper inputs plus complete aggregate')
    need(products['runtime.hepta']==dict(bytes=11133315,mode=420,sha256='8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d'),'separate complete fixed source aggregate')
    pins={n:(products[n]['bytes'],products[n]['sha256']) for n in sorted(prior_pins)}
    after='PINS = {\n'+''.join('    '+json.dumps(n)+': ('+str(v[0])+', '+json.dumps(v[1])+'),\n' for n,v in pins.items())+'}'
    edits=[(before,after),('Read-only exact sub3398 ELF/object mapping;','Read-only exact shared-Version sub3398 ELF/object mapping;'),('heptatorch.actual-sub3398-entry-elf-map.r153.v1','heptatorch.actual-sub3398-shared-entry-elf-map.r153.v1')]
    current=old;rows=[]
    for a,b in edits:
        need(current.count(a)==1 and a!=b,'unique exact mapper substitution');current=current.replace(a,b,1);rows.append(dict(before=a,after=b,count=1))
    restored=current
    for row in reversed(rows):
        need(restored.count(row['after'])==1,'unique complete mapper inverse');restored=restored.replace(row['after'],row['before'],1)
    need(restored==old,'entire original mapper inverse');compile(current,'new-actual-mapper','exec')
    OUT.mkdir(parents=True,exist_ok=False)
    outputs={'inspect_actual_abi.py':current.encode(),'actual-products.json':products_raw,'whole-inspector-inverse.json':encoded(dict(schema='heptatorch.sub3398-shared-actual-mapper-inverse.r153.v1',original=pin(old_raw),effective=pin(current.encode()),original_text=old,edits=rows,original_pins=prior_pins,effective_pins=pins,whole_inverse_exact=True,all_parser_object_mapping_and_reread_predicates_unchanged=True))}
    for name,raw in outputs.items():
        with (OUT/name).open('xb') as f:f.write(raw)
        need((OUT/name).read_bytes()==raw,'whole generated mapper input readback')
    print(json.dumps(dict(status='PASS_ACTUAL94_PRODUCTS_AND_WHOLE59_INPUT_MAPPER_INVERSE',files={n:pin(r) for n,r in outputs.items()},changed_inputs=[n for n in pins if pins[n]!=prior_pins[n]])))
if __name__=='__main__':main()
