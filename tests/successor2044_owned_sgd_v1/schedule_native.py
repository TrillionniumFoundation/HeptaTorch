"""The five original schedules through actual owned Optimizer commands 71--79.

No numerical SGD is implemented here. Only independently observed random
gradient inputs and original constructor parameters enter native requests.
Parameter/state values are retained for the separate official comparison;
all actual metadata, Version, membership and lifetime assertions are exact.
"""
import struct
import traceback

from common import HERE, module, need, write
from captured import new_case, reclaim
from failure_capture import preserve as preserve_failure

TENSOR_SHA='ecb9ccbfb012fae1d205598606e0280c8e30c094010078901373aba4b4289c9a'


def values_from_words(words):
    raw=struct.pack('<'+'I'*len(words),*words)
    values=struct.unpack('<'+'f'*len(words),raw)
    need(struct.pack('<'+'f'*len(values),*values)==raw,'input binary32 words survive serialization exactly')
    return list(values)


def values_record(check,token,expected,rtol,atol,comparison_module,*,opcode=10,start=None):
    command=(opcode,token)if start is None else(opcode,token,start,len(expected['binary32_words']))
    result=check.one(*command,label='original schedule complete numeric observation')
    words=expected['binary32_words']
    need(result['value']==len(words)and len(result['payload'])==4*len(words),'complete original numeric payload')
    actual=list(struct.unpack('<'+'I'*len(words),result['payload']))
    return dict(binary32_words=actual,numeric_comparison=comparison_module.compare_words(actual,words,rtol,atol))


def versions(expected,actual):
    pairs=[]
    for name,reference in expected['parameters'].items():
        pairs.append(dict(role='parameter',name=name,reference=reference['version'],
                          native=actual['parameters'][name]['metadata'][13]))
    for name,reference in expected['optimizer_state'].items():
        if reference['entry_exists']:
            pairs.append(dict(role='momentum_buffer',name=name,
                reference=reference['fields']['momentum_buffer']['tensor']['version'],
                native=actual['states'][name]['momentum']['metadata'][13]))
    need(all(p['native']==p['reference']for p in pairs),'every actual owned parameter/state Version exactly equals official observation')
    return pairs


def run(context,binary,directory,index,recipe,reference,*,replay_session=None):
    need(reference['case']==recipe['case']and reference['recipe']==recipe and reference['status']=='OBSERVED',
         'fixed exact original schedule and actual official measurement')
    need(len(reference['steps'])==recipe['steps']and all(s['step']==i and s['status']=='OBSERVED'
         for i,s in enumerate(reference['steps'],1)),'all original schedule steps retained')
    numeric=module(HERE/'schedule_tensor.py','owned_sgd_fixed_schedule_tensor',TENSOR_SHA)
    record,check,_=new_case(context,binary,directory,replay_session=replay_session)
    Replay=numeric.make_type(context.Replay)
    replay=Replay(check,context.codec,recipe['rtol'],recipe['atol'])
    row=dict(case=recipe['case'],index=index,status='RUNNING',steps=[],
             original_explicit_state_283_gap='OPEN_UNCHANGED',Version_exceptions_allowed=0,
             numeric_assertion='PENDING_SEPARATE_ORIGINAL_TORCH_ISCLOSE')
    try:
        # The original public reset prefix still contains precisely2 or300
        # Tensors. Only its obsolete explicit state slot is an inert empty
        # placeholder. Real momentum is a private owned Optimizer state.
        keep=recipe['retained_public_prefix']
        need(keep in(2,300),'original fixed public prefix length')
        commands=[context.codec.tensor([3],recipe['initial_parameter'],True)]
        commands.extend(context.codec.tensor([0],[])for _ in range(keep-1))
        results=check.run(commands,label='complete original public prefix with inert explicit-state placeholder')
        tokens=[r['value']for r in results]
        need(len(tokens)==len(set(tokens))==keep,'all actual public prefix tokens distinct')
        parameter=tokens[0]
        replay.params['p']=parameter
        optimizer=replay.opt_create([(['p'],{})],{key:recipe['config'][key]for key in
            ('lr','momentum','dampening','weight_decay','nesterov','maximize')})
        row['prefix']=dict(actual_tokens=tokens,retained_count=keep,placeholder=tokens[1],
            original_other_empty_padding=keep-2,private_momentum_state_not_a_prefix_tensor=True)
        row['initial']=replay.snapshot(reference['initial'],optimizer)
        row['initial_Version_pairs']=versions(reference['initial'],row['initial'])
        for step,observed in enumerate(reference['steps'],1):
            current=dict(step=step,status='RUNNING')
            row['steps'].append(current)
            current['zero_grad']=replay.clear(optimizer,none=False)
            current['after_zero_grad']=replay.snapshot(observed['after_zero_grad'],optimizer)
            current['after_zero_grad_Version_pairs']=versions(observed['after_zero_grad'],current['after_zero_grad'])
            gradient=observed['gradient_input']
            need(gradient['shape']==[3]and gradient['dtype']=='torch.float32'and not gradient['requires_grad'],
                 'only actual independent original generator input')
            input_values=values_from_words(gradient['binary32_words'])
            requests=[context.codec.tensor([3],input_values),
                      (2,3,parameter,context.wire.reference(1)),
                      (4,7,context.wire.reference(2))]
            products=check.run(requests,label='original multiply and reduce graph')
            ng,multiply,loss=(x['value']for x in products)
            check.values(ng,input_values)
            current['actual_graph_tokens']=dict(gradient_input=ng,multiply=multiply,loss=loss)
            current['loss']=values_record(check,loss,observed['loss'],recipe['rtol'],recipe['atol'],numeric)
            growths=[g for g in recipe['growth']if g['step']==step]
            need([g['recipe']for g in observed['growth_inputs']]==growths,'same two original capacity-growth inputs')
            current['growth']=[]
            for growth,expected in zip(growths,observed['growth_inputs']):
                shape=growth['shape']
                filler=check.make(38,len(shape),0,*shape,*([0]*(4-len(shape))),context.codec.bits(growth['value']))
                count=shape[0]*shape[1]
                meta=list(context.codec.words(check.one(13,filler)))
                need(meta[0:3]==[2,count,0]and meta[3:5]==shape and meta[15]==4*count,
                     'actual original one/twoMiB allocation and full geometry')
                tail=values_record(check,filler,expected['tail'],recipe['rtol'],recipe['atol'],numeric,
                                   opcode=39,start=count-growth['tail_elements'])
                current['growth'].append(dict(recipe=growth,actual_token=filler,metadata=meta,tail=tail))
            backward=check.one(7,loss,label='original legacy graph backward opcode7')
            current['backward']=dict(opcode=backward['code'],value=backward['value'],payload_hex=backward['payload'].hex())
            current['after_backward']=replay.snapshot(observed['after_backward'],optimizer)
            current['after_backward_Version_pairs']=versions(observed['after_backward'],current['after_backward'])
            current['step_result']=replay.step(optimizer)
            current['after_step']=replay.snapshot(observed['after_step'],optimizer)
            current['after_step_Version_pairs']=versions(observed['after_step'],current['after_step'])
            reset=check.one(33,keep,label='unchanged original reset prefix')
            current['reset']=dict(opcode=reset['code'],value=reset['value'],payload_hex=reset['payload'].hex())
            # Re-read the real owned objects after every reset. A private
            # momentum Tensor must survive without moving into the prefix.
            current['after_reset']=replay.snapshot(observed['after_step'],optimizer)
            current['after_reset_Version_pairs']=versions(observed['after_step'],current['after_reset'])
            current['status']='STRUCTURE_AND_VERSION_PASS_NUMERIC_CAPTURED'
        padding=list(context.codec.words(check.one(13,tokens[-1])))
        need(padding[0:4]==[1,0,0,0]and padding[13:16]==[0,0,0],
             'original last empty prefix Tensor remains unchanged')
        row['last_padding_metadata']=padding
        row['reclamation']=reclaim(context,record,check)
        record.finish()
        row['status']='PASS_OWNED_SGD_STRUCTURE_VERSION_PENDING_OFFICIAL_NUMERIC'
    except BaseException as error:
        row.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        if replay_session is None:
            try:
                row['failure_child_receipt']=preserve_failure(record)
            except BaseException as closing:
                row['failure_capture_error']=repr(closing)
        raise
    finally:
        row.update(frames=len(check.frames),original_frames=check.frames,
            exact_non_tolerance_comparisons=check.comparisons,recorded_snapshot_numeric_elements=replay.numeric_elements,
            rollback_bytes=check.rollback_bytes,full_owner_captures=len(record.owners),
            full_owner_objects=len(record.owner_objects),structural_frames=len(record.structural))
        if replay_session is None:
            write(directory/'case-report.json',row)
    return row,record
