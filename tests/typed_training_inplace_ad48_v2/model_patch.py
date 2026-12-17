"""Whole-file observer successor for the original F32 work/cache lifecycle."""
INIT = '''        self.workspaces = {}
        self.backward_epoch = 0
'''
REGISTER = '''        self.register_workspace(m, name, node)
'''
METHODS = '''
    def register_workspace(self, memory, name, node):
        item = self.known[name]
        snapshot = item["expected"]["snapshot"]
        eager = (node[72] == 0 and snapshot["requires_grad"]
                 and item["operation"] in (3, 6, 51))
        if not eager:
            b.need(node[20] == node[32] == 0,
                   "these exact factory/enable, detach and private-gradient routes have no eager F32 work")
            return
        size = 4 * snapshot["numel"]
        token = node[32]
        b.need(token > 0 and token >> 24 & 255 == 6,
               "actual independently owned original work Buffer")
        buffer = memory.row(6, token)
        storage = buffer[2]
        row = memory.row(2, storage)
        b.need(buffer == (token >> 32, 1, storage, 1, 0, 0, 0, 0),
               "all eight original eager work Buffer words")
        b.need(row == (storage >> 32, 1, row[2], size, (size + 15) & ~15, 1, 1, 0),
               "all eight original eager work Storage words")
        b.need(node[20] == (1 << 63) + row[2],
               "work pointer derived from independent Storage row, never data projection")
        b.need(all(storage != self.known[n]["storage"] for n in self.active()),
               "eager workspace is independent of every current Tensor data Storage")
        b.need(all(token != w["buffer"] and storage != w["storage"]
                   for w in self.workspaces.values()),
               "distinct original eager work allocations")
        start = memory.start + row[2]
        b.need(0 <= start <= len(memory.raw) - row[4]
               and memory.raw[start:start + size] == bytes(size),
               "entire original alloc zero fill and bounded aligned extent")
        self.workspaces[name] = dict(buffer=token, storage=storage, offset=row[2],
            size=size, capacity=(size + 15) & ~15, pointer=node[20], live=True)

    def after_backward(self, target):
        # F32 legacy partial_mark/history_push marks only differentiable edges.
        # Its success epilogue clears incoming/cache state, but retains epoch21.
        if self.known[target]["expected"]["snapshot"]["dtype"] != "torch.float32":
            return
        self.backward_epoch += 1
        visited = set()
        pending = [target]
        while pending:
            name = pending.pop()
            if name in visited:
                continue
            item = self.known[name]
            b.need(item["expected"]["snapshot"]["requires_grad"],
                   "every original visited gradient edge is differentiable")
            visited.add(name)
            pending.extend(parent for parent in self.edges.get(name, ())
                           if self.known[parent]["expected"]["snapshot"]["requires_grad"])
        for name in visited:
            self.known[name]["backward_epoch"] = self.backward_epoch
            if name in self.workspaces:
                self.workspaces[name]["live"] = False
        # A released Buffer's Storage may still be the actual private gradient's
        # independently checked data Storage. The full final table census decides
        # its reference count; no unconditional Storage deletion is assumed.

    def workspace_rows(self, n, raw, memory, active, expected, label):
        n.check("complete original F32 successful-backward epoch " + label,
                memory.q(24), self.backward_epoch)
        for name, work in self.workspaces.items():
            if name not in active or not work["live"]:
                b.need(work["buffer"] not in live_rows(memory, 6),
                       "released work Buffer capability is absent")
                continue
            token, storage = work["buffer"], work["storage"]
            b.need(token not in expected[6] and storage not in expected[2]
                   and all(storage != self.known[k]["storage"] for k in active),
                   "one independent current eager work allocation")
            expected[6][token] = (token >> 32, 1, storage, 1, 0, 0, 0, 0)
            expected[2][storage] = (storage >> 32, 1, work["offset"],
                work["size"], work["capacity"], 1, 1, 0)
            start = memory.start + work["offset"]
            n.check("all unvisited original eager workspace bytes " + label + "/" + name,
                    raw[start:start + work["size"]], bytes(work["size"]))
'''
WORDS = '''            words[21] = item.get("backward_epoch", 0)
            work = self.workspaces.get(name)
            if work is not None and work["live"]:
                words[20], words[32] = work["pointer"], work["buffer"]
'''
def changes():
    return [
        ('        self.observations = []\n',
         INIT + '        self.observations = []\n', 1),
        ('        return self.known[name]\n',
         REGISTER + '        return self.known[name]\n', 1),
        ('    def bind(self, owner, gradient):\n',
         METHODS + '\n    def bind(self, owner, gradient):\n', 1),
        ('        incoming = {name: 0 for name in self.known}\n',
         '        self.workspace_rows(n, raw, m, active, expected, label)\n'
         + '        incoming = {name: 0 for name in self.known}\n', 1),
        ('            words[75] = binary_incoming[name]\n',
         WORDS + '            words[75] = binary_incoming[name]\n', 1),
    ]
