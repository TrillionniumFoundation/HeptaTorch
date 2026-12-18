"""Derive exact new addresses only from the completed full object/image mapping."""
import hashlib,json,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=Path('/workspace/scratch/26f138161a0c/heptatorch-owner148-recovery-r151/family-proof/repository/tools/current_runtime/family_entry_abi_sub3398_r153_v1/abi_binding.py')
OUT=ROOT/'repository/tools/current_runtime/family_entry_abi_sub3398_shared_r153_v1'
BUILD=Path('/dev/shm/heptatorch-ng6-sub3398-shared-r153-cold-v2/native-first')
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
    old_raw=OLD.read_bytes();need(pin(old_raw)==dict(bytes=7685,sha256='af9b94e5e525379ce89008d5e9f66113031b32eb4b6da90ec6aefb260a1c74ec'),'whole original ABI binding')
    mapping_raw=(ROOT/'actual-local/complete-mapping.json').read_bytes();need(pin(mapping_raw)==dict(bytes=155161,sha256='8a4be2180d43a20850fb06151a90f60ef07e1ce56d488bf6171f71147c2def9d'),'entire actual new mapping')
    m=json.loads(mapping_raw)
    need(m['status']=='PASS_COMPLETE_OBJECT_IMAGE_MAPPING' and m['all_complete_inputs_reread_equal'] is True,'actual complete new mapping execution')
    addresses=(m['entry']['virtual_address'],m['owner_call']['virtual_address'],m['owner_call']['return_virtual_address'])
    need(addresses==(15648020,16710786,16710791),'measured exact entry/call/return addresses')
    old=old_raw.decode();new=old
    edits=[
      ('actual sub3398 entry ABI from complete source/object/image bytes.','actual sub3398 shared-Version entry ABI from complete source/object/image bytes.'),
      ('INSPECTOR = dict(bytes=18878, sha256="dc62bd0f5f9c4db5762df5c3306439235ca2d70a6826a23141033d6ef35304d5")','INSPECTOR = dict(bytes=18900, sha256="b5b7cbf7b1a2fbf936ac3f91454e379a0d0fd47101e30825b1e94982d29bf730")'),
      ('NATIVE = dict(bytes=12541952, sha256="49e451ca168e5ef12661eafbf95735f7925fb349ca7d13b77fb0bf6150e0a0f6")','NATIVE = dict(bytes=12541952, sha256="feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819")'),
      ('ENTRY, CALL, RETURN = 0xEEC4F4, 0xFEFC62, 0xFEFC67','ENTRY, CALL, RETURN = '+', '.join('0x%X'%x for x in addresses)),
      ('"actual sub3398 entry ABI: "','"actual sub3398 shared-Version entry ABI: "'),
      ('"fixed_actual_sub3398_elf_mapping_inspector"','"fixed_actual_sub3398_shared_elf_mapping_inspector"'),
      ('"heptatorch.actual-sub3398-entry-abi-binding.r153.v1"','"heptatorch.actual-sub3398-shared-entry-abi-binding.r153.v1"'),
      ('"PASS_COMPLETE_ACTUAL_SUB3398_ENTRY_ABI"','"PASS_COMPLETE_ACTUAL_SUB3398_SHARED_ENTRY_ABI"')]
    rows=[]
    for before,after in edits:
        need(new.count(before)==1 and before!=after,'unique exact ABI substitution');new=new.replace(before,after,1);rows.append(dict(before=before,after=after,count=1))
    restored=new
    for row in reversed(rows):
        need(restored.count(row['after'])==1,'unique complete ABI inverse');restored=restored.replace(row['after'],row['before'],1)
    need(restored==old,'every original semantic ABI predicate byte retained');compile(new,'exact-new-ABI-binding','exec')
    p=OUT/'abi_binding.py'
    with p.open('xb') as f:f.write(new.encode())
    inverse=dict(schema='heptatorch.sub3398-shared-ABI-whole-inverse.r153.v1',original=pin(old_raw),effective=pin(new.encode()),original_text=old,edits=rows,complete_actual_mapping=pin(mapping_raw),measured_addresses=list(addresses),whole_inverse_exact=True,all_semantic_argument_byte_checks_unchanged=True)
    with (OUT/'whole-binding-inverse.json').open('xb') as f:f.write(encoded(inverse))
    need(p.read_bytes()==new.encode(),'whole generated binding readback')
    module=types.ModuleType('actual_shared_version_ABI');module.__file__=str(p);exec(compile(p.read_bytes(),str(p),'exec'),module.__dict__)
    bound={}
    def bind(path):
        path=Path(path);a=path.stat();raw=path.read_bytes();b=path.stat();need(a==b,'stable full ABI input')
        need(str(path) not in bound or bound[str(path)]==pin(raw),'whole repeated ABI identity');bound[str(path)]=pin(raw);return raw
    result=module.verify(BUILD,bind)
    need(result['status']=='PASS_COMPLETE_ACTUAL_SUB3398_SHARED_ENTRY_ABI' and (result['entry_virtual_address'],result['owner_call_virtual_address'],result['return_virtual_address'])==addresses,'complete exact actual ABI result')
    for path,wanted in list(bound.items()):need(pin(bind(Path(path)))==wanted,'every complete actual input reread')
    report=encoded(result)
    with (ROOT/'actual-local/complete-abi.json').open('xb') as f:f.write(report)
    print(json.dumps(dict(status=result['status'],binding=pin(new.encode()),inverse=pin(encoded(inverse)),actual_report=pin(report),entry_virtual_address=addresses[0],return_virtual_address=addresses[2],complete_inputs=len(bound),all_complete_inputs_reread_equal=True,native_or_Torch_executed=False)))
if __name__=='__main__':main()
