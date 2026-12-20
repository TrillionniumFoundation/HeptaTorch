"""Attach conservative operand origins to the complete write cut."""
DESCRIPTOR_RESULTS={'dptr','private_tensor','rankn_views_base_private',
                    'u1542_rankn_adview_private_base','rankn_adview_common_private_base'}
SLOT_RESULTS={'so_slot_lookup','so_slot_at'}


def site_id(model, instruction):
    return '/'.join((model['unit'],model['function'],instruction['block'],str(instruction['position'])))


def annotate(I,O,model,roots):
    states,proof=O.compute(model)
    writes=[];lifetime=[];hints=[]
    for ins in model['instructions']:
        primitive=ins['operation']in I.WRITES
        called=ins['operation']=='call'and tuple(ins['resolved_target'])in roots
        life=ins['operation']in I.LIFETIME
        if not(primitive or called or life):continue
        row=dict(id=site_id(model,ins),unit=model['unit'],function=model['function'],
                 body=model['body'],block=ins['block'],position=ins['position'],operation=ins['operation'],
                 instruction=ins['instruction'],arguments=[O.describe(model,ref,states[ref])for ref in ins['arguments']],
                 excluded_from_protected_field_obligations=False,protected_field_separation_proved=False)
        if 'resolved_target'in ins:row['resolved_target']=ins['resolved_target']
        if life:
            lifetime.append(row)
            continue
        row['kind']='primitive'if primitive else'direct-writer-call'
        if primitive:
            row['primitive_destination_buffer_argument']=0
            row['primitive_destination_offset_argument']=2 if ins['operation']=='buffer.copy_range'else 1
            if ins['operation']=='buffer.store':row['primitive_byte_count']=1
            else:row['primitive_byte_count_argument']={'buffer.fill_range':2,'buffer.copy_range':4,'buffer.move_within':3}[ins['operation']]
        writes.append(row)
        # These are searchable source hints, not an alias or preservation proof.
        # The complete cut remains unchanged even for a nonmatching displacement.
        if not called or ins['resolved_target'][1]not in('putw','so_uput','put4'):continue
        assert len(ins['arguments'])==3 and ins['argument_types'][1]=='u64'
        row['named_word_writer_offset_operand']=1
        span=4 if ins['resolved_target'][1]=='put4'else 8
        for term in row['arguments'][1].get('terms',[]):
            target=term.get('resolved_target')
            if not target:continue
            offset=term['offset_modulo_width']
            if target[1]in DESCRIPTOR_RESULTS:
                fields=[field for field in(40,192,216,224)if offset<=field+7 and field<=offset+span-1]
                kind='descriptor-result'
            elif target[1]in SLOT_RESULTS:
                fields=[field for field in(16,24)if offset<=field+7 and field<=offset+span-1]
                kind='slot-result'
            else:continue
            if fields:
                hints.append(dict(site=row['id'],kind=kind,base_result=target,
                                  offset_modulo_u64=offset,overlapping_word_offsets=fields,
                                  nominal_span_requiring_existing_primitive_contract=span,
                                  source_hint_only=True,complete_candidate_set_is_all_write_sites=True))
    values={ref:O.describe(model,ref,value)for ref,value in sorted(states.items())}
    return dict(writes=writes,lifetime=lifetime,hints=hints,
                function=dict(unit=model['unit'],function=model['function'],body=model['body'],
                              fixedpoint=proof,all_value_origins=values,
                              whole_equations_in_previous_typed_inventory=True))
