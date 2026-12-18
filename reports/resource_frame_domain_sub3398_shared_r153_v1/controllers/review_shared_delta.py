"""Independent data-only review of the recorded Version failure and exact HIA fix."""
import ast,base64,gzip,hashlib,itertools,json,lzma,struct,types
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WORK=Path('/workspace/scratch/26f138161a0c')
PARENT=dict(bytes=11133259,sha256='4dd9f91236c10f7fc6418cc479f9ac0bf5a1aa02a02e9efad74e853892d8f8dc')
SOURCE=dict(bytes=11133315,sha256='8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d')
INPUTS={}
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,wanted=None,git=None):
    before=path.stat();raw=path.read_bytes();after=path.stat()
    need(before==after,'stable entire input '+str(path))
    if wanted is not None:need(pin(raw)==wanted,'entire pinned input '+str(path))
    if git is not None:need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==git,'complete Git blob identity')
    need(str(path) not in INPUTS or INPUTS[str(path)]==pin(raw),'unchanged repeated input')
    INPUTS[str(path)]=pin(raw);return raw
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def recorded_failure():
    script=read(ROOT/'inputs/original-case18-diagnostic.py',git='68abe23b35c5e2ae1cfca0a1902d534f4ba6a1f5')
    tree=ast.parse(script);assignments=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='compressed' for t in n.targets)]
    need(len(assignments)==1,'one complete archived Owner literal')
    call=assignments[0].value
    need(isinstance(call,ast.Call) and isinstance(call.func,ast.Attribute) and isinstance(call.func.value,ast.Name) and call.func.value.id=='base64' and call.func.attr=='b64decode' and len(call.args)==1 and not call.keywords,'data literal only, no producer code execution')
    value=ast.literal_eval(call.args[0]);need(type(value) is str,'complete immutable compressed payload')
    compressed=base64.b64decode(value,validate=True);decoder=lzma.LZMADecompressor();raw=decoder.decompress(compressed)
    need(decoder.eof and decoder.unused_data==b'' and pin(raw)==dict(bytes=699024,sha256='9f9865e21ec397772af8a609794acfb37e1fa7929be1b9d2b776ce5b0f3353e0'),'complete exact original Owner and compressed EOF')
    base=139264;mask=(1<<63)-1
    def q(at):
        need(type(at) is int and 0<=at<=len(raw)-8,'complete physical word extent');return struct.unpack_from('<Q',raw,at)[0]
    need(raw[64:72]==b'HTSINT02' and raw[base:base+8]==b'HTOSIN02' and q(base+8)==2 and q(base+48)==1,'actual complete current Owner headers')
    slots,pool=q(base+16),q(base+24)
    need(4<=slots<=65536 and slots&(slots-1)==0 and 16<=pool<=1<<30 and pool%16==0,'bounded physical state layout')
    start=base+144+552*slots;need(start+pool==len(raw),'whole physical state extent')
    def descriptor(index):
        need(type(index) is int and 0<index<q(8),'actual private index')
        page=q(4096+(index>>8)*8);need(page>>63==1,'relative page pointer')
        at=start+(page&mask)+(index&255)*672
        need(0<=at<=len(raw)-672,'all84 physical descriptor words')
        return struct.unpack_from('<84Q',raw,at)
    def table(kind,token):
        slot=token&0xffffff
        need(token>>24&255==kind and 0<slot<=slots,'exact typed table token')
        at=base+128+((kind-1)*slots+slot-1)*64;need(at+64<=start,'full table row before backing data')
        row=struct.unpack_from('<8Q',raw,at)
        need(row[0]==token>>32>0 and row[1]==1,'complete live generation')
        return row
    leaves=[(i,descriptor(i)) for i in range(1,q(8)) if (lambda n:n[30]==1 and n[38]>0 and n[4]==1 and n[5]==0)(descriptor(i))]
    need(len(leaves)==1,'one actual shared source leaf')
    index,leaf=leaves[0];gradient=descriptor(leaf[48])
    need(leaf[49]==gradient[40] and gradient[30]==1 and gradient[38]>0 and gradient[4:6]==(0,0),'live private gradient incarnation and no grad history')
    storage,version=table(2,gradient[27]),table(3,gradient[28]);tensor=table(1,gradient[24])
    need(tensor[2:4]==(gradient[27],gradient[28]) and tensor[6]==leaf[48] and gradient[72]==4,'whole actual Tensor/Storage/Version binding')
    rank=gradient[0];need(0<=rank<=4,'actual bounded rank')
    shape=list(gradient[12:12+rank]);strides=list(gradient[16:16+rank]);count=1
    for n in shape:count*=n
    need(count==gradient[1] and gradient[29]%8==0 and storage[3]%8==0,'whole shape, count and byte width')
    at=start+storage[2];need(start<=at<=len(raw)-storage[3],'whole physical F64 storage')
    physical=raw[at:at+storage[3]];offset=gradient[29]//8;logical=[]
    for coords in itertools.product(*(range(n) for n in shape)):
        at=8*(offset+sum(i*s for i,s in zip(coords,strides)))
        need(0<=at<=len(physical)-8,'whole logical F64 element extent');logical.append(physical[at:at+8])
    actual=dict(dtype='torch.float64',width=8,shape=shape,strides=strides,offset=offset,numel=count,storage_bytes=len(physical),physical_hex=physical.hex(),logical_hex=b''.join(logical).hex(),version=version[2])
    old_raw=read(ROOT/'inputs/original-case18-diagnostic.json',git='236e7c59dbc2008754444972e8b451898228069f');old=json.loads(old_raw)
    need(list(gradient)==old['all84gradient_words'] and actual=={k:v for k,v in old['actual'].items() if k!='is_view'},'every recorded gradient word and all physically decoded snapshot fields')
    reference_raw=read(WORK/'heptatorch-ng6-r151/sub36-reference-full.json',dict(bytes=2700729,sha256='f400a405661d06ab9136f402bf19cd870ae9a80b908e2901a3419041cb347a0f'),git='a8be549b23e0b7796be0439505c716ab43225ea9')
    reference=json.loads(reference_raw);expected=reference['rows'][18]['results'][0]['after']['left_gradient']['snapshot']
    need(expected==old['expected'],'entire original actual reference observation')
    differences={k:dict(actual=actual[k],expected=expected[k]) for k in actual if actual[k]!=expected[k]}
    need(differences=={'version':dict(actual=1,expected=0)},'exact originally observed Version-only mismatch')
    return dict(status='PASS_INDEPENDENT_ORIGINAL_RAW_OWNER_VERSION_DIAGNOSIS',case=18,owner=pin(raw),compressed_owner=pin(compressed),actual_physical_snapshot=actual,complete_expected_snapshot=expected,leaf_index=index,gradient_index=leaf[48],complete_gradient_words=list(gradient),actual_tensor_row=list(tensor),actual_storage_row=list(storage),actual_version_row=list(version),different_physical_fields=differences,native_or_Torch_reexecuted=False,producer_script_executed=False,original_is_view_field_not_rederived_by_physical_decoder=True)
def source_review():
    root=WORK/'heptatorch-owner148-recovery-r151/family-proof'
    basis_path=root/'repository/tools/current_runtime/resource_frame_domain_sub3398_r153_v1/family_source_static_basis.py'
    basis_raw=read(basis_path,dict(bytes=19350,sha256='76e881b21d28fd7dc7755fe684b00e4654b2ecca0f68afcb15676b782ed0e4ba'))
    basis=types.ModuleType('unchanged_sub3398_source_parser');basis.__file__=str(basis_path);exec(compile(basis_raw,str(basis_path),'exec'),basis.__dict__)
    original=read(root/'sub3398-source-r153-v1/measured-v1/aggregate.hepta',PARENT)
    effective=read(WORK/'heptatorch-ng6-r151/sub-r153-shared-v2/out/aggregate.hepta',SOURCE)
    inverse=json.loads(read(ROOT/'inputs/whole-immediate-inverse.json',git='38d1a66a6c8b30b95c9cef622284f0e161060bfa'))
    need(inverse['original']==PARENT and inverse['effective']==SOURCE and inverse['whole_immediate_parent_inverse'] is True,'entire source transition identity')
    before,after=inverse['before'].encode(),inverse['after'].encode()
    need(original.count(before)==1 and effective.count(after)==1 and original.replace(before,after,1)==effective and effective.replace(after,before,1)==original,'one exact whole aggregate forward and inverse edit')
    old,old_inventory=basis.census(original);new,new_inventory=basis.census(effective)
    changed=[n for n in old if old[n]!=new.get(n)]
    need(list(old)==list(new) and len(new)==3398 and changed==['f64binaryad_backward'],'all3397 other complete functions byte identical')
    need(old[changed[0]]==inverse['original_function'] and new[changed[0]]==inverse['effective_function'],'complete original and effective changed body')
    need(old_inventory==new_inventory,'entire state alias/write/family-address census unchanged')
    parsed=basis.parse(new['f64binaryad_backward']);shared=[s for s in parsed['sites'] if s['block']=='sub_shared']
    call=[s for s in shared if s['op']=='call'];need(len(call)==1 and call[0]['attr']=={'function':'f64binaryad_add_tensor'},'one fresh-result shared sum helper')
    need(call[0]['args']==['sub_shared_s','sub_shared_one','sub_shared_negative','sub_shared_gradient'] and basis.exact_constants(parsed,'sub_shared_one')==frozenset([1]),'exact source sum operation and unchanged two actual contributions')
    tensor=basis.parse(new['f64binaryad_add_tensor']);allocations=[s for s in tensor['sites'] if s['op']=='call' and s['attr']['function']=='typed_descriptor']
    need(len(allocations)==1 and allocations[0]['block']=='allocate','unchanged helper has an explicit fresh descriptor allocation')
    need(not any(s['op']=='call' and s['attr']['function']=='bump_version' for s in tensor['sites']),'replacement helper has no direct in-place Version bump')
    sum_parsed=basis.parse(old['f64binaryad_sum_computed']);bumps=[s for s in sum_parsed['sites'] if s['op']=='call' and s['attr']['function']=='bump_version']
    need(len(bumps)==1 and bumps[0]['block']=='bump' and bumps[0]['args']==['bump_s','bump_left'],'original shared sum explicitly bumped the contribution Version')
    return dict(status='PASS_EXACT_SHARED_BRANCH_DELTA_AND_COMPLETE_UNCHANGED_ALIAS_CENSUS',parent=PARENT,source=SOURCE,functions=3398,changed_functions=changed,unchanged_complete_functions=3397,whole_aggregate_inverse=True,complete_alias_inventory=new_inventory,all_original_alias_and_primitive_write_sites_identical=True,full_function_provenance=[dict(function=n,before=pin(old[n].encode()),after=pin(body.encode()),changed=old[n]!=body) for n,body in new.items()],selected_source_functions={n:dict(pin=pin(new[n].encode()),complete_source=new[n]) for n in ['f64binaryad_backward','f64binaryad_sum_computed','f64binaryad_add_tensor','f64binaryad_computed_leaf','f64inplacead_gradient_layout','f64savedfix_accumulate_body','f64ad_assign']},exact_shared_arguments=call[0],fresh_descriptor_allocation=allocations[0],original_inplace_version_bump=bumps[0],actual_new_native_numerical_result_qualified=False,global_static_family_proof_complete=False)
def main():
    failure=recorded_failure();source=source_review()
    for p,wanted in list(INPUTS.items()):read(Path(p),wanted)
    result=dict(schema='heptatorch.sub3398-shared-version-independent-review.r153.v1',status='PASS_COMPLETE_ORIGINAL_FAILURE_AND_EXACT_SOURCE_CHANGE_REVIEW',recorded_failure=failure,source_review=source,complete_inputs=INPUTS,all_complete_inputs_reread=True,native_or_Torch_executed=False,actual_new_native_numerical_result_qualified=False,full_pytorch_rewrite_complete=False)
    raw=encoded(result);out=ROOT/'review-v1';out.mkdir(exist_ok=False)
    (out/'report.json').write_bytes(raw);compressed=gzip.compress(raw,mtime=0,compresslevel=9);b64=base64.b64encode(compressed)+b'\n';(out/'report.json.gz.b64').write_bytes(b64)
    transport=dict(json=pin(raw),gzip=pin(compressed),base64=pin(b64));(out/'transport.json').write_bytes(encoded(transport))
    need((out/'report.json').read_bytes()==raw and gzip.decompress(base64.b64decode((out/'report.json.gz.b64').read_bytes(),validate=False))==raw,'whole portable report restoration')
    print(json.dumps(dict(status=result['status'],report=pin(raw),transport=transport,changed_functions=source['changed_functions'],functions=source['functions'],actual_new_native_numerical_result_qualified=False)))
if __name__=='__main__':main()
