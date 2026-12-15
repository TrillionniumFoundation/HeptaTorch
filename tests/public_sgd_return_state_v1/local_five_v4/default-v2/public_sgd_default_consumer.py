"""Real owned-state consumer for the three frozen default SGD recipes.

The logical plan is a client ledger. Its owned step is expanded into actual
71/72/76/77 calls; it is never encoded or reported as a legacy wire25 frame.
Every public return is resolved from a successful response. Optimizer arithmetic,
Torch inputs and the original numerical comparison remain outside this module.
"""
import hashlib
from pathlib import Path
import struct
import traceback

from common import IMAGE, need, pin, read, write
from captured import new_case, reclaim
from failure_capture import preserve as preserve_failure
from state_binding import PublicStateSGD, tensor_observation
from state_lifecycle import StateLifetime
from stream_capture import framework


def program_type(original):
    class PublicStateProgram(original):
        def __init__(self):
            super().__init__()
            self.outputs = {}
            self.state_steps = {}
            self.previous_state = None
            self.parameter = None
            self.last_step = 0

        def handle(self, slot):
            logical = super().handle(slot)
            ordinal = len(self.commands)-1
            need(ordinal >= 0 and self.commands[ordinal][0] in (1,2,4,72),
                 'only actual constructors and public returned-state producers')
            need(logical not in self.outputs, 'unique logical result identity')
            self.outputs[logical] = ordinal
            return logical

        def momentum(self, x, state, step, lr, momentum, dampening, wd, nesterov):
            need(step == self.last_step+1 and 1 <= step <= 6,
                 'all six original mathematical steps in original order')
            if step == 1:
                need(x == 1 and state == 2, 'original parameter and real old zero state')
                self.parameter = x
            else:
                need(x == self.parameter and state == self.previous_state,
                     'caller explicitly consumes the preceding returned state')
            at = len(self.commands)
            # The client record denotes the new public API, not a raw wire72.
            returned = self.make(72, x, state, step)
            self.state_steps[at] = dict(parameter=x, prior_state=state, step=step,
                returned_state=returned, config=dict(lr=lr, momentum=momentum,
                dampening=dampening, weight_decay=wd, nesterov=nesterov, maximize=False))
            self.previous_state, self.last_step = returned, step
            return returned

        def reset_graph(self, keep):
            raise AssertionError('public-state consumer uses exact registered releases, never destructive wire33')

        def encode(self):
            raise AssertionError('owned-state client ledger requires real response-bound execution')

    return PublicStateProgram


def execute(program, binary, output, case, *, replay_session=None, original_directory=None):
    """Retain all frames, complete eight-table Owner, state and Saved lifetimes."""
    binary = Path(binary).resolve(strict=True)
    need(pin(read(binary))['sha256'] == IMAGE, 'selected exact diagnostic image')
    output = Path(output).absolute()
    need(output.parent.resolve(strict=True) == output.parent
         and not output.exists() and not output.is_symlink(), 'new consumer evidence directory')
    need(program.last_step == 6 and len(program.state_steps) == 6, 'all original six steps')
    need(len(program.commands) > 0 and set(row[0] for row in program.commands) <= {1,2,4,7,8,10,11,72},
         'only the exact original three-SGD operation subdomain')
    need(not program.extra and not program.configs, 'no hidden old optimizer or extra payload')
    need(set(program.blobs) == {i for i,row in enumerate(program.commands) if row[0] == 1},
         'every complete original tensor input is retained')
    producer = {v:k for k,v in program.outputs.items()}
    need(len(producer) == len(program.outputs) and set(producer) ==
         {i for i,row in enumerate(program.commands) if row[0] in (1,2,4,72)},
         'every logical result has one explicit actual response')
    output.mkdir()
    context = framework(output/'journals')
    need((replay_session is None) == (original_directory is None), 'explicit original replay directory pair')
    directory = output/'native' if replay_session is None else Path(original_directory).resolve(strict=True)
    record, check, replay = new_case(context,binary if replay_session is None else None,directory,
                                     replay_session=replay_session)
    logical = {}
    pending = []
    results = []
    binding = lifetime = None
    report = dict(schema='heptatorch.public-state.default-sgd-consumer.v1',
        status='RUNNING',case=case,original_steps=6,Version_exceptions_allowed=0,
        legacy_wire25_executed=False,legacy_wire33_executed=False,
        optimizer_arithmetic_in_client=False,public_state_returns=[],client_response_bindings=[],
        mathematical_input_ledger=[list(row)for row in program.commands],
        tensor_input_hex={str(i):value.hex()for i,value in program.blobs.items()},
        original_public_state_283_gap='OPEN_HISTORICAL_DIFFERENT_API',
        numeric_comparison='PENDING_ORIGINAL_STRICT_TORCH_BLOCK')

    def token(value):
        need(value in logical, 'actual prior successful response for every operand')
        return logical[value]

    try:
        for i, command in enumerate(program.commands):
            code = command[0]
            start = record.session.frames
            if code == 1:
                answer = check.one(1,*command[1:7],context.codec.Blob(program.blobs[i]),
                                   label='unchanged default SGD complete input tensor')
            elif code == 2:
                answer = check.one(2,command[1],token(command[2]),token(command[3]),
                                   label='unchanged default SGD multiplication')
            elif code == 4:
                answer = check.one(4,command[1],token(command[2]),
                                   label='unchanged default SGD reduction')
            elif code in (7,8,10,11):
                answer = check.one(code,token(command[1]),label='unchanged default SGD public operation')
            else:
                entry = program.state_steps[i]
                need(command[1:4] == [entry['parameter'],entry['prior_state'],entry['step']],
                     'complete public-state ledger and its explicit return')
                step = entry['step']
                if binding is None:
                    replay.params = {'p':token(entry['parameter'])}
                    binding = PublicStateSGD(context,record,check,replay,
                        token(entry['parameter']),token(entry['prior_state']),entry['config'])
                    binding.track(*pending);pending=[]
                    lifetime = StateLifetime(context,record,check,binding)
                    report['initial_lifecycle'] = lifetime.initial
                    report['config'] = dict(entry['config'])
                else:
                    need(entry['config'] == report['config']
                         and token(entry['prior_state']) == binding.current_state,
                         'same actual owned optimizer and returned state across six steps')
                transition = binding.step()
                if step == 1:lifetime.bind_first_return()
                before = lifetime.capture('default-before-reset-'+str(step),step)
                reset = binding.reset_step()
                after = lifetime.capture('default-after-reset-'+str(step),step)
                state = tensor_observation(check,binding.current_state)
                parameter = tensor_observation(check,binding.parameter)
                need(state['metadata'][13] == 2*(step-1) and parameter['metadata'][13] == step,
                     'actual lazy-owned and parameter Version counters, no exceptions or rewinding')
                report['public_state_returns'].append(dict(step=step,transition=transition,
                    before_reset=before,reset=reset,after_reset=after,
                    actual_parameter=parameter,actual_state=state))
                # This is an explicit client result, separately labelled from
                # the original raw native responses retained in native/.
                answer = dict(code=72,value=binding.current_state,payload=b'')
            if i in producer:
                logical_id = producer[i];actual = answer['value']
                need(actual > 0 and actual >> 24 & 255 == 1, 'actual typed public Tensor return')
                need(answer['payload'] == b'', 'actual Tensor result carries no fabricated data')
                logical[logical_id] = actual
                report['client_response_bindings'].append(dict(command=i,logical=logical_id,
                    actual_native=actual,first_actual_frame=start+1,last_actual_frame=record.session.frames,
                    public_step_expanded=code==72))
                if code != 72 and logical_id not in (1,2):
                    if binding is None:pending.append(actual)
                    else:binding.track(actual)
            results.append((code,answer['value'],answer['payload']))
        need(binding is not None and not pending and not binding.transients and binding.step_number==6,
             'complete six-step consumer graph lifecycle')
        report['final_lifecycle'] = lifetime.release_observations()
        report['reclamation'] = reclaim(context,record,check)
        record.finish()
        need(record.session.poll()==0, 'actual native EOF and zero exit')
        report['status']='PASS_DEFAULT_SGD_STRUCTURE_VERSION_LIFETIME_NUMERIC_PENDING'
    except BaseException as error:
        report.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        if replay_session is None:
            try:report['failure_child_receipt']=preserve_failure(record)
            except BaseException as closing:report['failure_capture_error']=repr(closing)
        raise
    finally:
        report.update(frames=len(check.frames),full_owner_captures=len(record.owners),
            full_owner_objects=len(record.owner_objects),structural_frames=len(record.structural),
            complete_client_records=[dict(code=code,value=value,payload_hex=payload.hex())for code,value,payload in results],
            rollback_bytes=check.rollback_bytes,actual_numeric_predicate_executed=False)
        if replay_session is None:
            write(directory/'case-report.json',report)
        elif report['status']=='PASS_DEFAULT_SGD_STRUCTURE_VERSION_LIFETIME_NUMERIC_PENDING':
            from stream_replay_record import compare_capture
            proof=compare_capture(record,replay_session,report)
            write(output/'pure-complete.json',proof)
        write(output/'consumer-report.json',report)
    return results,report
