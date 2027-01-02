def audit_wire(C, P, directory, row, image):
    result = P.audit_trace(directory)
    requests = P.frames((directory / 'requests.frames.bin').read_bytes(), b'HTOWNR01')
    responses = P.frames((directory / 'responses.frames.bin').read_bytes(), b'HTOWNS01')
    transport = json.loads((directory / 'transport.json').read_bytes())
    C.need(transport['binary_before'] == transport['binary_after'] ==
           {key: image[key] for key in ('bytes', 'sha256')}, 'whole executed image unchanged')
    C.need(len(requests) == len(responses), 'complete paired frame population')
    calls, backwards, schedulers, audits, refusals, commands = [], [], [], [], [], []
    for index, ((request, request_wire), (response, response_wire)) in enumerate(zip(requests, responses)):
        C.need(len(request) >= 32 and struct.unpack_from('<Q', request, 16)[0] == len(request),
               'complete original request extent')
        count = struct.unpack_from('<Q', request, 8)[0]
        magic, version, result_count, status = struct.unpack_from('<8s3Q', response)
        C.need(magic == b'HTORSP03' and version == 3, 'original response version')
        fields = [struct.unpack_from('<8Q', request, 32 + item * 64) for item in range(count)]
        commands.append(fields)
        if status:
            C.need(result_count == 0 and len(response) == 32, 'complete atomic refusal')
            refusals.append(dict(frame=index + 1, status=status, commands=[list(x) for x in fields],
                                 request=C.pin(request_wire), response=C.pin(response_wire)))
            continue
        C.need(result_count == count, 'all original response records')
        offset = 32
        for command_index, command in enumerate(fields):
            opcode, error, value, size = struct.unpack_from('<4Q', response, offset)
            offset += 32
            C.need(opcode == command[0] and error == 0 and offset + size <= len(response),
                   'complete corresponding result')
            payload = response[offset:offset + size]
            offset += size
            item = dict(frame=index + 1, command_index=command_index,
                        fields=list(command), value=value, payload_hex=payload.hex())
            if opcode == 3 and command[1] == 65560:
                C.need(count == 1 and request[:8] == b'HTORCH03' and command[7] == 0,
                       'original public RReLU command')
                expected = row['rrelu_calls'][len(calls)]
                C.need(command[2] == expected['input_handle'] and
                       value == expected['output_handle'] and not payload,
                       'same input and published output handles')
                C.need(command[3] == row['spec']['lower_word'] and
                       command[4] == row['spec']['upper_word'] and
                       command[5] == int(expected['training']), 'complete scalar arguments')
                item.update(request=C.pin(request_wire), response=C.pin(response_wire))
                calls.append(item)
            if opcode in (57, 58):
                backwards.append(item)
            if opcode == 3 and command[1] == 61131:
                schedulers.append(item)
            if opcode == 53:
                C.need(value == 1 and not payload, 'complete successful public object audit')
                audits.append(index + 1)
        C.need(offset == len(response), 'complete response EOF')
    C.need(len(calls) == len(backwards) == len(row['spec']['training']),
           'exact application and backward execution counts')
    C.need(len(schedulers) >= len(row['spec']['training']), 'actual native scheduler updates')
    C.need(len(audits) == len(row['stages']) == len(row['audit_windows']),
           'one actual public audit per observation')
    associated = []
    for window in row['audit_windows']:
        first, last = window['first_frame'], window['last_frame']
        C.need(1 <= first <= last <= len(commands), 'bounded actual audit window')
        selected = [frame for frame in audits if first <= frame <= last]
        C.need(len(selected) == 1, 'exactly one opcode53 in this observation window')
        for frame in range(first, last + 1):
            for command in commands[frame - 1]:
                C.need(command[0] == 53 or (command[0] == 96 and command[1] == 2),
                       'only public audit and read-only synchronization inside audit window')
        associated.append(dict(label=window['label'], first_frame=first,
                               last_frame=last, actual_public53_frame=selected[0]))
    C.need(len({x['actual_public53_frame'] for x in associated}) == len(audits),
           'unique complete audit association')
    result.update(rrelu_calls=calls, backwards=backwards, scheduler_commands=schedulers,
                  public53_frames=audits, exact_public53_associations=associated,
                  original_refusals=refusals, all_frames_successful=not refusals)
    return result


def run_case(C, P, h, request, spec, expected, deadline, report):
    native = request['kind'] == 'candidate-native'
    out = Path(request['output'])
    trace = out / ('case-%02d.trace' % spec['case'])
    row = dict(case=spec['case'], spec=spec, status='FAIL', stages=[], public53=[],
               audit_windows=[], rrelu_calls=[], numeric_differences=[], metadata_differences=[])
    report['cases'].append(row)
    session, error, finished = None, None, False
    retained = []
    initial_children = P.children() if native else []
    try:
        P.guard(deadline)
        if native:
            row['session_constructor_entered'] = True
            session = h.TensorSession(Path(request['image']['path']),
                                      expected_sha256=request['image']['content']['sha256'],
                                      timeout=min(15, deadline - time.monotonic()), trace_directory=trace)
            row['session_constructor_returned'] = True
            report['native_HIA_executed'] = True
            identity = P.process_identity(session.native.pid)
            C.need(identity is not None and identity['ppid'] == os.getpid() and
                   identity['pgrp'] == identity['session'] == identity['pid'], 'owned native child')
            row['native_process'] = identity
            with (out / 'NATIVE_CHILDREN.jsonl').open('a') as stream:
                stream.write(json.dumps(identity, sort_keys=True) + '\n')
            def make(bits, shape, requires_grad):
                value = session.from_bytes(struct.pack('<' + 'I' * len(bits), *bits), shape,
                                           dtype=h.float32, requires_grad=requires_grad)
                retained.append(value)
                return value
            h.manual_seed(spec['seed'], session=session)
            snapshot = C.native_snapshot
            def rng():
                state = h.get_rng_state(session=session)
                retained.append(state)
                data = state.to_bytes()
                C.need(len(data) == 5056, 'complete native CPU RNG state')
                return data.hex()
        else:
            def make(bits, shape, requires_grad):
                values = [struct.unpack('<f', struct.pack('<I', word))[0] for word in bits]
                value = h.tensor(values, dtype=h.float32).reshape(shape)
                value.requires_grad_(requires_grad)
                retained.append(value)
                return value
            h.manual_seed(spec['seed'])
            snapshot = C.reference_snapshot
            def rng():
                data = bytes(h.get_rng_state().tolist())
                C.need(len(data) == 5056, 'complete fixed Torch CPU RNG state')
                return data.hex()
        parameters = [make(bits, spec['shape'], True) for bits in spec['parameter_bits']]
        def f64(word):
            return struct.unpack('<d', struct.pack('<Q', word))[0]
        groups = [dict(params=[p], lr=f64(word)) for p, word in zip(parameters, spec['lr_words'])]
        optimizer = h.optim.SGD(groups, lr=f64(spec['lr_words'][0]),
                                momentum=f64(spec['momentum_word']),
                                weight_decay=f64(spec['weight_decay_word']))
        scheduler = h.optim.lr_scheduler.StepLR(optimizer, step_size=spec['step_size'],
                                                gamma=f64(spec['gamma_word']))
        activation = h.nn.RReLU(f64(spec['lower_word']), f64(spec['upper_word']))
        def canonical(value):
            if isinstance(value, h.Tensor):
                retained.append(value)
                return dict(tensor=snapshot(value))
            if type(value) is float:
                return dict(float64_word=struct.unpack('<Q', struct.pack('<d', value))[0])
            if type(value) is dict:
                return dict(ordered_items=[[canonical(key), canonical(item)] for key, item in value.items()])
            if type(value) in (list, tuple):
                return dict(sequence_type=type(value).__name__, values=[canonical(item) for item in value])
            C.need(value is None or type(value) in (bool, int, str), 'complete supported public state type')
            return value
        def observe(label, tensors=None):
            gradients = [parameter.grad for parameter in parameters]
            retained.extend(value for value in gradients if value is not None)
            observation = dict(parameters=[snapshot(value) for value in parameters],
                               gradients=[None if value is None else snapshot(value) for value in gradients],
                               optimizer=canonical(optimizer.state_dict()),
                               scheduler=canonical(scheduler.state_dict()), rng_state=rng())
            if tensors is not None:
                observation['tensors'] = {name: snapshot(value) for name, value in tensors.items()}
                observation['graphs'] = {name: graph_observation(value) for name, value in tensors.items()}
            differences = []
            if expected is not None:
                stage = expected['stages'][len(row['stages'])]
                C.need(stage['label'] == label, 'fixed observation order')
                differences = C.differences(observation, stage['observation'])
            row['stages'].append(dict(label=label, observation=observation, differences=differences))
            for difference in differences:
                target = row['numeric_differences'] if any(part in difference['path'] for part in
                         ('/logical_bits', '/rng_state', '/float64_word')) else row['metadata_differences']
                target.append(dict(stage=label, **difference))
            if native:
                first = session.native._completed + 1
                P.owner_audit(session, row, label, deadline)
                row['audit_windows'].append(dict(label=label, first_frame=first,
                                                 last_frame=session.native._completed))
        observe('initial')
        for iteration, training in enumerate(spec['training']):
            P.guard(deadline)
            optimizer.zero_grad(set_to_none=True)
            activation.train(training)
            if spec['join'] == 'cat':
                joined = h.cat([parameters[0], parameters[1], parameters[0]], dim=0)
                x = joined
            elif spec['join'] == 'stack':
                joined = h.stack([parameters[0], parameters[1], parameters[0]], dim=0)
                x = joined
            elif spec['join'] == 'views':
                views = [value.transpose(0, 1) for value in parameters]
                constant = make(spec['constant_bits'], spec['shape'], False)
                retained.extend(views)
                joined = h.cat([views[0], constant, views[1]], dim=0)
                x = h.stack([joined, joined], dim=1)
            elif spec['join'] == 'empty':
                joined = h.cat(parameters, dim=0)
                x = h.stack([joined, joined, joined], dim=0)
            else:
                raise AssertionError('fixed declared join')
            y = activation(x)
            loss = y.sum()
            retained.extend([joined, x, y, loss])
            if native:
                row['rrelu_calls'].append(dict(iteration=iteration, training=training,
                                                input_handle=x._handle, output_handle=y._handle))
            observe('iteration-%d-forward' % iteration,
                    dict(joined=joined, input=x, output=y, loss=loss))
            loss.backward()
            observe('iteration-%d-backward' % iteration)
            optimizer.step()
            observe('iteration-%d-optimizer' % iteration)
            scheduler.step()
            observe('iteration-%d-scheduler' % iteration)
        C.need(len(row['stages']) == 1 + 4 * len(spec['training']), 'every declared training stage')
        if native:
            session.close()
            row['wire'] = audit_wire(C, P, trace, row, request['image']['content'])
            row['terminal'] = P.ensure_session_gone(session, initial_children)
        P.guard(deadline)
        finished = True
        passed = not row['numeric_differences'] and not row['metadata_differences']
        if native:
            passed = passed and row['wire']['all_frames_successful']
        row['status'] = ('PASS_ACTUAL_NATIVE_TRAINING_CASE' if native else
                         'PASS_ACTUAL_FIXED_TORCH_TRAINING_CASE') if passed else 'FAIL_COMPLETE_TRAINING_OBSERVATION'
    except BaseException as caught:
        error = caught
        row['failure'] = dict(type=type(caught).__name__, message=str(caught), traceback=traceback.format_exc())
    finally:
        if native and not finished and session is not None and not session.native.closed:
            try:
                session.native.__exit__(type(error) if error else RuntimeError, error, None)
            except BaseException as caught:
                row['cleanup_failure'] = dict(type=type(caught).__name__, message=str(caught))
        if native:
            row['remaining_children'] = P.children()
            if trace.exists():
                row['complete_trace_files'] = {p.name: C.pin(p.read_bytes()) for p in sorted(trace.iterdir()) if p.is_file()}
        row['finished_observation_and_close'] = finished
        C.put(out / ('case-%02d.RESULT.json' % spec['case']), C.enc(row))
        print(json.dumps(dict(case=spec['case'], status=row['status'], stages=len(row['stages']),
                              numeric_differences=len(row['numeric_differences']),
                              metadata_differences=len(row['metadata_differences']),
                              failure=row.get('failure'))), flush=True)
    if isinstance(error, (P.CohortDeadline, TimeoutError, MemoryError)):
        raise error
    C.need(not row.get('remaining_children'), 'no native descendants remain')
    return row
