"""Exact original eight inputs and additional actual lifetime observations."""
import struct
from pathlib import Path

class Tensors:
    def __init__(self,c,directory,replay=False):
        self.c,self.directory,self.replay=c,Path(directory),replay
        self.files={}
        if not replay:
            (self.directory/'tensor-blobs').mkdir(exist_ok=False)
    def blob(self,raw):
        c=self.c;pin=c.bytes_pin(raw)
        relative='tensor-blobs/'+pin['sha256']+'.bin'
        path=self.directory/relative
        if relative not in self.files:
            if not self.replay:
                with path.open('xb') as target:target.write(raw)
            c.need(c.read(path,pin)==raw,'complete actual Tensor bytes match their physical original')
            self.files[relative]=dict(path=relative,**pin)
        return self.files[relative]
    def tensor(self,value):
        return {**value,'logical':self.blob(value['logical']),'storage':self.blob(value['storage'])}

def private_base(bound,snapshot,endpoint,raw,index):
    """Decode only a real retained base; no invented public read after release."""
    o,c=bound.owner,bound.c;w=o.w
    node=o._live_node(snapshot,index,'actual-retained-private-view-base')
    role=o.half_role(snapshot,index)
    c.need(role['role']=='single-view111-base' and index not in endpoint['checks']['public_nodes'],
           'actual base retained by exactly one view after its public Tensor release')
    storage=o._live_row(snapshot,2,w(node,216),'retained-base-actual-Storage')
    version=o._live_row(snapshot,3,w(node,224),'retained-base-actual-Version')
    start=o.BASE+144+552*snapshot['header']['slots']
    physical=raw[start+storage[2]:start+storage[2]+storage[3]]
    c.need(len(physical)==4 and node[12:16]==[2,0,0,0] and node[16:20]==[1,0,0,0]
           and w(node,232)==0,'exact complete private base layout and four actual bytes')
    return dict(dtype={5:'torch.float16',6:'torch.bfloat16'}[w(node,576)],device='cpu',
        element_size=2,shape=[2],strides=[1],numel=2,storage_bytes=4,
        storage_offset_elements=0,storage_offset_bytes=0,version=version[2],
        requires_grad=False,is_leaf=True,is_view=False,grad_fn=None,grad_is_none=True,retains_grad=False,
        tensor_identity=str(w(node,320)),storage_identity=str(w(node,216)),base_tensor_identity=None,
        native_version_identity=w(node,224),native_public_token=None,native_node=index,
        logical=physical,storage=physical,owner=endpoint,
        observation='complete actual retained private Owner; no live public capability used')

def execute_case(bound,native,case,blobs):
    c,o=bound.c,bound.owner
    initial,initial_endpoint,initial_raw=native.capture('case-initial-complete-owner')
    c.need(not initial['nodes'] and not initial_raw,'new real native process starts with empty owner')
    raw=struct.pack('<2H',*case['words'])
    source_initial=None
    if case['same_frame_factory']:
        body=bound.view.original_FE_packet(case['dtype'])
        status,records=native.exchange(body,'exact-original-FE-factory-and-view')
        c.need(status==0 and len(records)==2 and [r['opcode'] for r in records]==[97,111],
               'whole original two-command FE transaction succeeds')
        source,result=[r['value'] for r in records]
        source_initial_observation='after successful atomic factory97/FE1/view111; no intermediate Owner observed'
    else:
        source=native.create(case['dtype'],case['shape'],raw)
        source_initial=blobs.tensor(native.tensor(source))
        source_initial_observation='actual public source before alias/view command'
        if case['opcode']==111:
            result=native.view(source,case['shape'],case['strides'],case['offset'])
        else:
            result=native.one(case['opcode'],source)['value']
    source_row=native.tensor(source);result_row=native.tensor(result)
    c.need(source!=result and source_row['tensor_identity']!=result_row['tensor_identity']
           and source_row['storage_identity']==result_row['storage_identity'],
           'distinct actual source/result Tensors sharing the complete actual Storage')
    if case['opcode']==111:
        c.need(result_row['is_view'] and result_row['base_tensor_identity']==source_row['tensor_identity'],
               'actual low-rank view owns exact actual source Tensor incarnation')
    else:
        c.need(not result_row['is_view'] and result_row['base_tensor_identity'] is None,
               'actual detach/data alias has no ViewInfo')
    c.need(source_row['logical']==result_row['logical']==raw
           and source_row['storage']==result_row['storage']==raw,
           'all four initial actual source and alias bytes equal exact original input bytes')
    marks=[dict(label='after-alias',source=blobs.tensor(source_row),result=blobs.tensor(result_row))]
    if source_initial is None:
        source_initial=marks[0]['source']
    source_index,source_incarnation=source_row['native_node'],source_row['tensor_identity']
    # These raw words encode literal command inputs2.0/3.0. Expected outputs
    # are observed independently from actual fixed Torch, never evaluated here.
    native.one(100,result,0x4000,0)
    marks.append(dict(label='after-fill-result-2',source=blobs.tensor(native.tensor(source)),
                      result=blobs.tensor(native.tensor(result))))
    native.one(100,source,0x4200 if case['dtype']==5 else 0x4040,0)
    marks.append(dict(label='after-fill-source-3',source=blobs.tensor(native.tensor(source)),
                      result=blobs.tensor(native.tensor(result))))
    native.one(41,source)
    after,after_endpoint,after_raw=native.capture('after-source-public-release-complete-owner')
    current=after['nodes'].get(str(source_index))
    retained=bool(current and o.w(current,304) and str(o.w(current,320))==source_incarnation)
    c.need(retained==(case['opcode']==111),'actual source Tensor retained exactly for owning view')
    source_base=blobs.tensor(private_base(bound,after,after_endpoint,after_raw,source_index)) if retained else None
    result_after_source_release=blobs.tensor(native.tensor(result))
    native.one(41,result)
    final,final_endpoint,final_raw=native.capture('after-last-result-release-complete-owner')
    released=bound.view.final_release(o,final)
    return dict(case=case,initial_owner=initial_endpoint,source_initial=source_initial,
        source_initial_observation=source_initial_observation,marks=marks,
        after_source_release=dict(actual_source_Tensor_retained=retained,
            retained_base=source_base,result=result_after_source_release,owner=after_endpoint),
        after_last_release=dict(owner=final_endpoint,release=released),
        literal_mutation_commands=dict(result_fill_word=0x4000,
            source_fill_word=0x4200 if case['dtype']==5 else 0x4040),
        original_control_and_new_lifetime_sequence_share_no_other_case_process=True,
        numerical_Torch_reference_compared_here=False,full_process_heap_coverage_claimed=False)
