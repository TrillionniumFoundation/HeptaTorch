"""A public SGD state binding backed by the native owned Optimizer object.

This module implements no optimizer arithmetic. A step uses 72 and returns the
actual state Tensor from 77. A caller's old explicit-state Tensor is an ordinary
independent object, never an address that can be retargeted to the new state.

reset_step releases only the graph objects registered by this consumer. It is
deliberately distinct from legacy wire33's destructive public-prefix reset.
"""
import struct


def need(value, message):
    if not value:
        raise AssertionError(message)


def words(record):
    need(len(record['payload']) % 8 == 0, 'complete native word payload')
    return list(struct.unpack('<'+'Q'*(len(record['payload'])//8), record['payload']))


def tensor_observation(check, token):
    metadata = words(check.one(13, token, label='public state actual complete metadata'))
    need(len(metadata) == 16, 'ordinary F32 sixteen-word metadata')
    values = check.one(10, token, label='public state actual complete values')
    need(values['value'] == metadata[1] and len(values['payload']) == 4*metadata[1],
         'whole Tensor values agree with actual geometry')
    return dict(token=token, metadata=metadata, binary32_words=list(struct.unpack(
        '<'+'I'*metadata[1], values['payload'])))


class PublicStateSGD:
    """One real owned-SGD state for one parameter, with explicit public returns."""
    def __init__(self, context, record, check, replay, parameter, old_state, config):
        self.context, self.record, self.check, self.replay = context, record, check, replay
        need(replay.params == {'p': parameter}, 'one explicit original parameter binding')
        self.parameter, self.old_state = parameter, old_state
        self.old_before = tensor_observation(check, old_state)
        need(self.old_before['metadata'][0:3] == [1, 3, 0]
             and self.old_before['binary32_words'] == [0, 0, 0],
             'the original public three-element zero state is retained unchanged')
        self.optimizer = replay.opt_create([(['p'], {})], {key: config[key] for key in
            ('lr', 'momentum', 'dampening', 'weight_decay', 'nesterov', 'maximize')})
        self.current_state = None
        self.current_uid = None
        self.step_number = 0
        self.transients = []
        self.protected = {'parameter': parameter, 'old_state': old_state}
        self.closed = False
        absent = check.one(76, self.optimizer, 0, 0)
        inventory = words(absent)
        need(absent['value'] == 0 and len(inventory) == 4 and inventory[1:] == [0, 0, 0],
             'real owned momentum state is initially absent')
        read_absent = check.one(77, self.optimizer, 0, 0, 0)
        need(read_absent['value'] == 0 and read_absent['payload'] == b'',
             'public state lookup does not eagerly allocate a buffer')
        self.initial_inventory = inventory

    def protect(self, name, token):
        need(not self.closed and name not in self.protected
             and token not in self.transients, 'distinct live externally owned role')
        need(token >> 24 & 255 == 1, 'protected role is a real Tensor token')
        self.protected[name] = token

    def track(self, *tokens):
        need(not self.closed, 'active public state binding')
        for token in tokens:
            need(token >> 24 & 255 == 1 and token not in self.transients
                 and token not in self.protected.values(),
                 'each newly created transient is registered exactly once')
            self.transients.append(token)

    def zero_grad(self):
        need(not self.closed and not self.transients, 'previous step graph is released')
        return self.replay.clear(self.optimizer, none=False)

    def step(self):
        need(not self.closed, 'active public state binding')
        result = self.replay.step(self.optimizer)
        entry = self.check.one(76, self.optimizer, 0, 0)
        inventory = words(entry)
        need(entry['value'] == 1 and len(inventory) == 4 and inventory[1] == 1
             and inventory[2] > 0, 'actual native momentum entry and Tensor incarnation')
        returned = self.check.make(77, self.optimizer, 0, 0, 0)
        need(returned >> 24 & 255 == 1 and returned != self.old_state,
             'step returns a real new Tensor, never the old explicit state')
        self.replay.bind_incarnation(returned, inventory[2])
        actual = tensor_observation(self.check, returned)
        old = tensor_observation(self.check, self.old_state)
        need(old == self.old_before, 'old explicit state values, Version and identity were not mutated')
        need(actual['metadata'][11] != old['metadata'][11]
             and actual['metadata'][12] != old['metadata'][12],
             'owned state has genuinely independent Storage and Version')
        if self.current_state is not None:
            need(returned == self.current_state and inventory[2] == self.current_uid,
                 'subsequent updates preserve the public state Tensor and incarnation')
        self.current_state, self.current_uid = returned, inventory[2]
        self.protected['returned_state'] = returned
        self.step_number += 1
        return dict(result=result, state=returned, incarnation=inventory[2],
                    inventory=inventory, observation=actual, step=self.step_number)

    def reset_step(self):
        """Release this step's real graph objects, preserving every external role."""
        need(not self.closed and self.current_state is not None, 'step created actual owned state')
        before = {name: tensor_observation(self.check, token)
                  for name, token in self.protected.items()}
        whole_before = self.record.owner('public-state-reset-before', True)
        released = []
        for token in reversed(self.transients):
            current = self.record.owner('public-state-reset-public-precondition', True)
            memory = self.context.observer.Memory(current['bytes'])
            row = memory.row(1, token)
            descriptor = memory.node(row[6])
            need(descriptor[24] == token and descriptor[25] == 1,
                 'consumer owns precisely the public reference it releases')
            self.check.one(41, token, label='release exact registered step transient')
            released.append(token)
        self.transients = []
        self.check.audit()
        after = {name: tensor_observation(self.check, token)
                 for name, token in self.protected.items()}
        need(before == after, 'all caller-owned Tensor/Storage/Version/value identities survive reset')
        whole_after = self.record.owner('public-state-reset-after', True)
        live = self.context.arena.live_tables(self.context.observer.Memory(whole_after['bytes']))['1']
        need(not any(token in live for token in released), 'all registered transient Tensor rows reclaimed')
        need(set(self.protected.values()).issubset(live), 'all protected real Tensor rows remain live')
        return dict(api='release_registered_step_graph', legacy_wire33_executed=False,
                    released=released, before=before, after=after,
                    owner_before_sha256=self.context.native.sha(whole_before['bytes']),
                    owner_after_sha256=self.context.native.sha(whole_after['bytes']),
                    full_eight_table_audit=True)

    def drop_optimizer(self):
        need(not self.closed and not self.transients, 'no pending consumer graph on optimizer destruction')
        returned_before = tensor_observation(self.check, self.current_state)
        answer = self.check.one(78, self.optimizer, label='drop real optimizer while public returned state is held')
        returned_after = tensor_observation(self.check, self.current_state)
        need(returned_before == returned_after, 'public returned state outlives its optimizer unchanged')
        self.closed = True
        return dict(opcode=answer['code'], value=answer['value'], payload_hex=answer['payload'].hex(),
                    returned_before=returned_before, returned_after=returned_after)
