"""Independent finite same-image coexistence. HIA alone computes product results."""
import collections, itertools, json, math, struct
from pathlib import Path

B = I = CORE = None
need = None

def packed(words):
    return struct.pack("<" + "Q" * len(words), *words)

def f32(values):
    return struct.pack("<" + "f" * len(values), *values)

def raw16(dtype, values):
    if dtype == 5:
        return b"".join(struct.pack("<e", v) for v in values)
    result = bytearray()
    for value in values:
        bits = struct.unpack("<I", struct.pack("<f", value))[0]
        need(bits & 65535 == 0, "chosen dyadic BF16 expected value is exactly representable")
        result.extend(struct.pack("<H", bits >> 16))
    return bytes(result)

def public_count(n):
    word = n[25]
    if word < 2:
        return word
    need(word >> 32 == 1 and word & 0xffffffff >= 2, "exact encoded public acquisition count")
    return word & 0xffffffff

def whole_audit(case, label, saved, optimizers, reclaimed=False):
    state = case.session.owner()
    m = case.observer.Memory(state["bytes"])
    arena = case.observer.arena
    pages = arena.inspect(m, reclaimed=reclaimed)
    tables = arena.live_tables(m)
    active = {i: m.node(i) for i in range(1, m.q(8)) if m.node(i)[38] == 1}
    need(set(tables["1"]) == {n[24] for n in active.values()}, (label, "all Tensor rows including private originals"))
    sr, vr = collections.Counter(), collections.Counter()
    gradients = collections.Counter(n[48] for n in active.values() if n[45])
    for index, n in active.items():
        tr = m.row(1, n[24])
        need(n[30] == 1 and tr[6] == index and n[40] > 0, (label, "all real descriptor incarnations"))
        public_count(n)
        need(n[42] == n[46] == n[47] == 0 and all(n[j] == 0 for j in range(52, 72)),
             (label, "all graph and optimizer scratch clear after transaction"))
        need(n[50] == gradients[index], (label, "all actual gradient binding owners"))
        if n[45]:
            need(n[45] == 1 and n[48] in active and active[n[48]][40] == n[49], "live exact gradient identity")
        else:
            need(n[48] == n[49] == 0, "absent binding has no residual identity")
        data_row, data = m.storage(n[27])
        need(tr[2:6] == (n[27], n[28], n[29], max(0, len(data) - n[29])), "exact Tensor Storage/Version/span")
        sr[n[27]] += 1
        vr[n[28]] += 1
    need(set(tables["5"]) == set(saved), (label, "all declared Saved rows"))
    need(set(tables["8"]) == set(optimizers), (label, "all declared optimizer rows"))
    need(not tables["4"] and not tables["7"], (label, "no undeclared Weak or other owner rows"))
    for hr in tables["6"].values():
        need(hr[3] == 1, "all one-owned Hold rows")
        sr[hr[2]] += 1
    need(set(tables["2"]) == set(sr) and set(tables["3"]) == set(vr), (label, "complete Storage and Version census"))
    for token, count in sr.items():
        need(tables["2"][token][5:] == (count, 1, 0), (label, "all exact strong/implicit-weak references", token, count))
    for token, count in vr.items():
        need(tables["3"][token][3:] == (count, 0, 0, 0, 0), (label, "all exact Version references", token, count))
    for index in range(1, m.q(8)):
        if index not in active:
            n = m.node(index)
            need(n[25] == n[26] == n[30] == n[38] == n[39] == n[50] == 0, "reclaimed descriptors own nothing")
    if reclaimed:
        holds = {p["hold_token"] for p in pages["descriptor_pages"]}
        storage = {m.row(6, h)[2] for h in holds}
        expected = {"1": set(), "2": storage, "3": set(), "4": set(), "5": set(), "6": holds, "7": set(), "8": set()}
        need({k: set(v) for k, v in tables.items()} == expected, "complete final eight-table reclamation")
    record = dict(label=label, frame=case.session.frames, owner_sha256=B.sha(state["bytes"]),
                  owner_bytes=state["length"], tables={k:{str(t):list(r) for t,r in rows.items()} for k,rows in tables.items()},
                  arena=pages, active_nodes={str(k):list(v) for k,v in active.items()},
                  all_eight_tables_and_references_checked=True)
    case.audit_records.append(record)
    case.retain_owner(label + "-complete-eight-tables", state)
    return m

class SavedBridge:
    """Two real Saved references keep an F32 AD leaf and its real grad alive."""
    def __init__(self, case, label, public_retained=False):
        self.case, self.label = case, label
        self.saved = {}
        self.stable = False
        self.public_retained = public_retained
        self.extra_private = 0
        self.factor = 1
        self.version = 0
        self.root_values = [0.5, -0.25]
        self.seed_values = [1.0, -0.5]
        self.row = dict(shape=[2])
        self.public, = case.call([case.wire.tensor([2], self.root_values)], label + "-create-F32")
        self.public = self.public["value"]
        row, = case.call([(90, self.public, 1, 0, 0, 0, 0, 0)], label + "-enable-real-F32-leaf")
        need(row["value"] == self.public and not row["payload"], "same F32 leaf enable")
        seed, = case.call([case.wire.tensor([2], self.seed_values)], label + "-create-F32-seed")
        self.seed = seed["value"]
        case.ack([(57, self.public, self.seed, 0, 0, 0, 0, 0)], label + "-real-backward")
        grad, = case.call([(91, self.public, 0, 0, 0, 0, 0, 0)], label + "-get-real-grad")
        self.grad = grad["value"]
        m = case.observer.Memory(case.session.owner()["bytes"])
        p = CORE.node_state(m, m.row(1, self.public)[6])
        self.node, self.uid = p["node"], p["incarnation"]
        self.storage, self.version_handle = p["storage"], p["version_handle"]
        self.grad_node = m.row(1, self.grad)[6]
        self.grad_uid = m.node(self.grad_node)[40]
        if not public_retained:
            self.save("first")
            self.save("twin")
            case.ack([(147, 1, 5, self.public, 0, 0, 0, 0)], label + "-drop-last-F32-public")
            self.public = None
            self.check("Saved-only-entry")
            self.fingerprint = self.image()
            self.stable = True

    def save(self, name):
        row, = self.case.call([(60001, 1, 1, self.public, 0, 0, 0, 0)], self.label + "-save-" + name)
        need(row["value"] >> 24 & 255 == 5 and not row["payload"], "real Saved token")
        self.saved[name] = dict(token=row["value"], version=self.version)

    def image(self):
        m = self.case.observer.Memory(self.case.session.owner()["bytes"])
        node = m.node(self.node)
        grad = m.node(self.grad_node)
        return dict(node=list(node), tensor=list(m.row(1, node[24])), data=list(m.storage(node[27])),
                    version=list(m.row(3, node[28])), grad_node=list(grad), grad_tensor=list(m.row(1, grad[24])),
                    grad_data=list(m.storage(grad[27])), grad_version=list(m.row(3, grad[28])),
                    saved={name:CORE.saved_image(m, value, self.row, self.node, self.uid) for name,value in self.saved.items()})

    def check(self, label):
        m = self.case.observer.Memory(self.case.session.owner()["bytes"])
        p = CORE.node_state(m, self.node)
        n = m.node(self.node)
        need(p["incarnation"] == self.uid and p["storage"] == self.storage and p["version_handle"] == self.version_handle,
             "original F32 TensorImpl/UID/Storage/Version retained")
        need(p["logical_hex"] == f32(self.root_values).hex() and p["physical_hex"] == f32(self.root_values).hex()
             and p["version"] == self.version and p["shape"] == [2] and p["strides"] == [1] and p["requires_grad"],
             "all original F32 data, layout, Version and AD metadata")
        need(public_count(n) == int(self.public is not None) and n[39] == len(self.saved) + self.extra_private
             and n[26] == n[39] and n[11] == n[42] == n[75] == 0, "exact F32 public/Saved/optimizer private ownership")
        need(n[45] == 1 and n[48] == self.grad_node and n[49] == self.grad_uid, "original real gradient binding survives")
        g = CORE.node_state(m, self.grad_node)
        need(g["logical_hex"] == f32([v*self.factor for v in self.seed_values]).hex()
             and g["incarnation"] == self.grad_uid and not g["requires_grad"]
             and g["all_private"] == g["gradient_owners"] == 1, "retained real HIA gradient and exact owner")
        for value in self.saved.values():
            CORE.saved_image(m, value, self.row, self.node, self.uid)
        self.case.bridge_checks += 1
        self.case.bridge_images.append(dict(label=self.label + "-" + label, frame=self.case.session.frames,
            original=CORE.snapshot17(p), gradient=CORE.snapshot17(g), node=self.node, uid=self.uid,
            private_saved=n[39], public_count=public_count(n), saved_tokens=sorted(v["token"] for v in self.saved.values())))
        if self.stable:
            need(self.image() == self.fingerprint, "every byte of Saved-only F32 descriptor/gradient/storage/metadata unchanged across foreign-family transaction")

    def close(self, label, saved_last):
        self.stable = False
        first = self.saved["first"]["token"]
        old_token = self.case.observer.Memory(self.case.session.owner()["bytes"]).node(self.node)[24]
        row, = self.case.call([(60001, 1, 3, first, 0, 0, 0, 0)], label + "-revive-original-F32")
        self.public = row["value"]
        need(self.public != old_token and not row["payload"], "new public token for the same Saved-only node")
        m = self.case.observer.Memory(self.case.session.owner()["bytes"])
        need(m.row(1, self.public)[6] == self.node and m.node(self.node)[40] == self.uid, "exact original AD identity revived")
        row, = self.case.call([(91, self.public, 0, 0, 0, 0, 0, 0)], label + "-same-retained-grad")
        need(row["value"] == self.grad and not row["payload"], "same published gradient identity")
        self.case.ack([(57, self.public, self.seed, 0, 0, 0, 0, 0)], label + "-backward-after-foreign-family")
        self.factor = 2
        self.check("accumulated")
        self.case.ack([(70, self.public, 0, 0, 0, 0, 0, 0)], label + "-clear-F32-binding")
        m = self.case.observer.Memory(self.case.session.owner()["bytes"])
        need(m.node(self.node)[45] == m.node(self.node)[48] == m.node(self.node)[49] == 0
             and m.node(self.grad_node)[26] == m.node(self.grad_node)[50] == 0, "public gradient survives exact binding clear")
        g = CORE.node_state(m, self.grad_node)
        need(g["logical_hex"] == f32([2.0, -1.0]).hex(), "public old gradient bytes remain")
        self.case.ack([(147, 1, 5, self.grad, 0, 0, 0, 0)], label + "-drop-old-grad")
        if saved_last:
            self.case.ack([(147, 1, 5, self.public, 0, 0, 0, 0)], label + "-drop-public-before-Saved")
            self.public = None
        for name in ("first", "twin"):
            self.case.ack([(60001, 1, 4, self.saved.pop(name)["token"], 0, 0, 0, 0)], label + "-drop-Saved-" + name)
        if not saved_last:
            self.case.ack([(147, 1, 5, self.public, 0, 0, 0, 0)], label + "-drop-public-after-Saved")
            self.public = None
        self.case.ack([(147, 1, 5, self.seed, 0, 0, 0, 0)], label + "-drop-F32-seed")
        m = self.case.observer.Memory(self.case.session.owner()["bytes"])
        need(m.node(self.node)[25] == m.node(self.node)[26] == m.node(self.node)[38] == 0, "original reclaimed after final owner")
        need(m.node(self.grad_node)[25] == m.node(self.grad_node)[26] == m.node(self.grad_node)[38] == 0, "independent old gradient reclaimed")
        self.case.bridge_reclamations += 1

class FamilyMixin:
    def __init__(self, *args, **kwargs):
        self.bridge = None
        self.bridge_checks = self.bridge_reclamations = 0
        self.bridge_images = []
        self.audit_records = []
        self.graph_index = 0
        super().__init__(*args, **kwargs)

    def call(self, *args, **kwargs):
        rows = super().call(*args, **kwargs)
        if self.bridge is not None and self.bridge.stable:
            self.bridge.check("foreign-frame")
        return rows

    def setup(self, label):
        super().setup(label)
        self.graph_index += 1
        self.bridge = SavedBridge(self, label + "-Saved")
        whole_audit(self, label + "-mixed-setup", {v["token"] for v in self.bridge.saved.values()}, set())

    def release_all(self, label):
        whole_audit(self, label + "-before-mixed-release", {v["token"] for v in self.bridge.saved.values()}, set())
        self.bridge.close(label, saved_last=self.graph_index == 1)
        self.bridge = None
        super().release_all(label)
        whole_audit(self, label + "-mixed-final-eight-tables", set(), set(), reclaimed=True)

    def execute(self):
        row = super().execute()
        need(self.bridge_reclamations == 2 and self.bridge_checks > 0, "two original Saved-only AD lifetimes")
        row.update(saved_original_lifetimes=2, saved_original_checks=self.bridge_checks,
                   saved_original_reclamations=self.bridge_reclamations,
                   strict_original_isolation_body_unchanged=True)
        return row

class MixedBase:
    def __init__(self, name, wire, observer, binary, output):
        self.spec = dict(name=name)
        self.output, self.wire, self.observer = output, wire, observer
        output.mkdir()
        self.session = wire.Session(binary, directory=output / "transport")
        self.tokens, self.calls, self.events, self.owners = {}, [], [], []
        self.refusals = self.rollbacks = 0
        self.bridge_checks = self.bridge_reclamations = 0
        self.bridge_images, self.audit_records = [], []
        self.bridge = None
        self.mode = 0

    def call(self, commands, label, error=0, readonly=False):
        records = B.Case.call(self, commands, label, error=error, readonly=readonly)
        state = self.session.owner()
        need(struct.unpack_from("<Q", state["bytes"], 4088)[0] == self.mode, (label, "exact committed family"))
        self.retain_owner(label + "-postframe", state)
        if self.bridge is not None and self.bridge.stable:
            self.bridge.check("mixed-frame")
        return records

    def bad(self):
        return (60001, 2, 2, 0, 0, 0, 0, 0)

    def reject(self, commands, label, error=7):
        self.call(commands, label, error=error)
        self.rollbacks += 1

    def narrow(self, handle, dim=0, start=0, length=1):
        return (60002, 1, 1, handle, dim, start, length, 0)

    def assert_copy(self, source, output, shape, expected_raw):
        m = self.observer.Memory(self.session.owner()["bytes"])
        row = m.row(1, source)
        parent = m.node(row[6])
        p = m.tensor(output)
        need(p["shape"] == shape and p["strides"] == I.strides(shape)
             and p["numel"] == math.prod(shape) and p["offset"] == 0
             and p["physical_hex"] == expected_raw.hex() and p["logical_hex"] == expected_raw.hex()
             and p["version"] == 0 and not p["requires_grad"] and not p["is_view"], "complete independent canonical narrow copy")
        need(p["storage"] != parent[27] and p["version_handle"] != parent[28]
             and p["node"] != row[6] and p["storage_references"] == 1, "new independent Tensor, Storage and Version")
        n = m.node(p["node"])
        need(n[26] == n[39] == n[50] == n[75] == 0, "narrow output has no hidden Saved/optimizer/view owners")
        return p

class F32OptimizerCase(MixedBase):
    def __init__(self, save_first, saved_last, *args):
        self.save_first, self.saved_last = save_first, saved_last
        name = "F32-" + ("save-first" if save_first else "optimizer-first") + "-" + ("Saved-last" if saved_last else "optimizer-last")
        super().__init__(name, *args)

    def execute(self):
        bridge = SavedBridge(self, self.spec["name"], public_retained=True)
        self.bridge = bridge
        h = bridge.public
        cfg = [self.wire.bits(0.25), self.wire.bits(0.5), 0, 0, 0, 0]
        create = (71, 0, self.wire.Payload(packed(cfg)), self.wire.Payload(packed([1,1,0,0,0,0,0,0,0,h])), 0,0,0,0)
        if self.save_first:
            bridge.save("first")
            bridge.check("saved-before-optimizer")
        self.reject([create, self.bad()], "late-optimizer-create-with-Saved")
        row, = self.call([create], "create-kind0-owned-optimizer")
        optimizer = row["value"]
        need(optimizer >> 24 & 255 == 8 and row["payload"] == packed([1,1,1,0]), "actual kind0 optimizer identity/inventory")
        bridge.extra_private = 1
        if not self.save_first:
            bridge.save("first")
        bridge.check("same-node-Saved-and-optimizer")
        whole_audit(self, "same-node-all-owners", {v["token"] for v in bridge.saved.values()}, {optimizer})
        self.reject([self.narrow(h)], "requires-grad-F32-private312-rejects-narrow")
        self.reject([self.narrow(bridge.seed), self.bad()], "late-noAD-narrow-allocation-rollback")
        copy, = self.call([self.narrow(bridge.seed)], "noAD-seed-narrow-positive")
        self.assert_copy(bridge.seed, copy["value"], [1], f32([1.0]))
        self.ack([(147,1,5,copy["value"],0,0,0,0)], "release-positive-copy")
        self.reject([(72,optimizer,0,0,0,0,0,0), self.bad()], "late-owned-step-full-rollback")
        bridge.check("after-step-rollback")
        self.ack([(72,optimizer,0,0,0,0,0,0)], "actual-owned-SGD-step")
        bridge.root_values = [0.25, -0.125]
        bridge.version = 1
        # optimizer_plan_group retains the parameter once for the newly present state key.
        # It is distinct from the occurrence retain; optimizer_drop releases both.
        bridge.extra_private = 2
        bridge.check("actual-step-preserved-Saved-identity")
        for action in (2,3):
            self.reject([(60001,1,action,bridge.saved["first"]["token"],0,0,0,0)], "stale-Version-" + str(action), error=6)
        self.reject([self.narrow(h)], "stale-Saved-AD-narrow-still-exact7")
        row, = self.call([(77,optimizer,0,0,0,0,0,0)], "publish-kind0-momentum")
        momentum = row["value"]
        need(momentum and not row["payload"], "real nonempty owned momentum")
        m = self.observer.Memory(self.session.owner()["bytes"])
        mp = CORE.node_state(m, m.row(1,momentum)[6])
        need(mp["logical_hex"] == f32([1.0,-0.5]).hex() and mp["saved_private"] == 1
             and mp["storage"] != bridge.storage, "independent kind0 momentum with exact optimizer retain")
        opt = m.row(8, optimizer)
        need(opt[3:] == (1,1,1,0,0), "exact original kind0 optimizer row")
        _, state_raw = m.storage(m.row(6,opt[2])[2])
        need(list(struct.unpack("<"+"Q"*(len(state_raw)//8),state_raw)) ==
             [1,1,*cfg,*cfg,0,1,bridge.node,bridge.uid,0,1,mp["node"],mp["incarnation"]],
             "complete kind0 state key and momentum metadata explain both parameter retains")
        whole_audit(self, "after-owned-mutation", {v["token"] for v in bridge.saved.values()}, {optimizer})
        self.ack([(147,1,5,h,0,0,0,0)], "drop-last-public-with-both-private-owners")
        bridge.public = None
        bridge.check("private-Saved-plus-optimizer")
        if self.saved_last:
            self.ack([(78,optimizer,0,0,0,0,0,0)], "optimizer-first-release")
            bridge.extra_private = 0
            optimizer = None
            bridge.check("Saved-only-after-optimizer-release")
        token = bridge.saved.pop("first")["token"]
        self.ack([(60001,1,4,token,0,0,0,0)], "release-stale-Saved")
        if optimizer is not None:
            bridge.check("optimizer-only-after-Saved-release")
            self.ack([(78,optimizer,0,0,0,0,0,0)], "optimizer-last-release")
            optimizer = None
        m = self.observer.Memory(self.session.owner()["bytes"])
        need(m.node(bridge.node)[38] == m.node(bridge.node)[26] == 0, "last private owner reclaims original leaf")
        gp = CORE.node_state(m, bridge.grad_node)
        need(gp["logical_hex"] == f32([1.0,-0.5]).hex() and gp["all_private"] == 0, "public grad survives original reclamation")
        mp = CORE.node_state(m, m.row(1,momentum)[6])
        need(mp["logical_hex"] == f32([1.0,-0.5]).hex() and mp["all_private"] == 0, "public state survives optimizer reclamation")
        for name, handle in (("momentum",momentum),("gradient",bridge.grad),("seed",bridge.seed)):
            self.ack([(147,1,5,handle,0,0,0,0)], "drop-final-" + name)
        self.bridge = None
        whole_audit(self, "all-eight-tables-empty", set(), set(), reclaimed=True)
        need(self.refusals == self.rollbacks == 7, "exact independent F32 rejection/rollback denominator")
        self.session.finish()
        self.save()
        return dict(name=self.spec["name"], status="PASS_SAVED_SAME_F32_OPTIMIZER_NARROW_NATIVE_ONLY",
                    frames=self.session.frames, refusals=self.refusals, bridge_checks=self.bridge_checks,
                    save_before_optimizer=self.save_first, Saved_released_last=self.saved_last,
                    exact_stale_Version_errors=2, actual_steps=1, final_complete_reclamation=True)

class TypedOptimizerCase(MixedBase):
    def __init__(self, dtype, rank, *args):
        self.dtype, self.rank = dtype, rank
        super().__init__("kind3-dtype%d-rank%d" % (dtype,rank), *args)

    def create(self, shape, values, label):
        step = I.strides(shape)
        data = raw16(self.dtype, values)
        geo = I.geometry(self.dtype, shape, step, 0, len(values))
        row, = self.call([(147,1,1,self.wire.Payload(geo),len(geo),self.wire.Payload(data),len(data),0)], label)
        need(row["value"] and not row["payload"], "real typed source")
        return row["value"]

    def execute(self):
        self.bridge = SavedBridge(self, "kind3-independent-Saved")
        shape = [2] + [1] * (self.rank-1)
        parameter = self.create(shape, [1.0,1.0], "create-typed-parameter")
        row, = self.call([(202,1,1,parameter,0,0,0,0)], "enable-typed-AD")
        need(row["value"] == parameter and not row["payload"], "same typed leaf")
        geo = I.geometry(self.dtype, shape, I.strides(shape), 0, 2)
        row, = self.call([(211,1,1,parameter,self.wire.Payload(geo),len(geo),0,0)], "identity-view")
        alias = row["value"]
        seed = self.create(shape,[0.5,0.5],"create-typed-seed")
        self.mode = 220
        self.ack([(220,1,1,alias,seed,1,0,0)], "actual-family220-backward")
        row, = self.call([(220,1,2,parameter,0,0,0,0)], "publish-typed-gradient")
        gradient = row["value"]
        cfg = [self.wire.bits(0.25),self.wire.bits(0.5),0,self.wire.bits(0.25),0,0]
        create = (71,3,self.wire.Payload(packed(cfg)),self.wire.Payload(packed([1,1,0,0,0,0,0,0,0,parameter])),0,0,0,0)
        self.reject([create,self.bad()], "late-kind3-create-rollback")
        row, = self.call([create], "create-kind3-optimizer")
        optimizer = row["value"]
        need(optimizer >> 24 & 255 == 8 and row["payload"] == packed([1,1,1,0]), "kind3 exact original creation reply")
        # Both commands use rankn_lookup before their operation-specific admit.
        # The optimizer-held typed AD descriptor is outside that public noAD
        # descriptor domain: exact lookup error9, with unchanged whole Owner.
        self.reject([(60001,1,1,parameter,0,0,0,0)], "Saved60001-rejects-typed-kind3-parameter", error=9)
        self.reject([self.narrow(parameter)], "typed-AD-private312-rejects-narrow", error=9)
        momentum = None
        for index,(param_value,momentum_value) in enumerate(((0.8125,0.75),(0.54296875,1.078125)),1):
            self.reject([(72,optimizer,0,0,0,0,0,0),self.bad()], "late-kind3-step-%d" % index)
            self.ack([(72,optimizer,0,0,0,0,0,0)], "real-kind3-step-%d" % index)
            row, = self.call([(77,optimizer,0,0,0,0,0,0)], "publish-kind3-state-%d" % index)
            need(row["value"] and not row["payload"] and (momentum is None or row["value"] == momentum), "same actual momentum Tensor")
            momentum = row["value"]
            m = self.observer.Memory(self.session.owner()["bytes"])
            pp = B.decode(m,parameter,True,self.observer)
            mp = B.decode(m,momentum,True,self.observer)
            pn,mn = pp["descriptor"],mp["descriptor"]
            need(pp["data"] == raw16(self.dtype,[param_value,param_value]) and pp["image"]["version"] == index,
                 "HIA kind3 parameter arithmetic and Version")
            need(mp["data"] == raw16(self.dtype,[momentum_value,momentum_value]) and mp["image"]["version"] == 2*(index-1),
                 "HIA momentum arithmetic and exact original state Version")
            need(pn[39] == 2 and pn[26] == 4 and pn[11] == pn[75] == 1
                 and mn[39] == mn[26] == 1 and mn[50] == 0, "exact kind3 parameter/momentum owner fields")
            need(mn[27] != pn[27] and mn[28] != pn[28], "kind3 momentum independent Storage/Version")
            opt = m.row(8,optimizer)
            need(opt[3:] == (1,1,1,0,3), "true optimizer kind3 rather than F32 legacy kind")
            hr = m.row(6,opt[2]); _,meta = m.storage(hr[2])
            need(list(struct.unpack("<"+"Q"*(len(meta)//8),meta)) ==
                 [1,1,*cfg,*cfg,0,1,pp["node"],pn[40],0,1,mp["node"],mn[40]],
                 "complete kind3 metadata words and original parameter/state incarnations")
            whole_audit(self,"kind3-step-%d-all-eight" % index,
                {v["token"] for v in self.bridge.saved.values()},{optimizer})
            self.reject([self.narrow(momentum),self.bad()], "late-kind3-owned-momentum-copy-%d" % index)
            copy, = self.call([self.narrow(momentum)], "kind3-owned-noAD-momentum-copy-%d" % index)
            self.assert_copy(momentum,copy["value"],[1]*self.rank,raw16(self.dtype,[momentum_value]))
            self.ack([(147,1,5,copy["value"],0,0,0,0)], "drop-kind3-copy-%d" % index)
        self.ack([(73,optimizer,1,0,0,0,0,0)], "kind3-clear-grad-none")
        m = self.observer.Memory(self.session.owner()["bytes"])
        need(m.node(m.row(1,parameter)[6])[45] == 0 and m.node(m.row(1,gradient)[6])[50] == 0, "exact typed grad unbind")
        if self.rank == 5:
            self.ack([(78,optimizer,0,0,0,0,0,0)], "kind3-optimizer-before-public-release")
            optimizer = None
        self.ack([(211,1,4,alias,0,0,0,0)], "drop-typed-view")
        self.ack([(211,1,4,parameter,0,0,0,0)], "drop-typed-public-parameter")
        if optimizer is not None:
            self.ack([(78,optimizer,0,0,0,0,0,0)], "kind3-optimizer-after-public-release")
        for op,act,name,handle in ((220,6,"gradient",gradient),(147,5,"momentum",momentum),(147,5,"seed",seed)):
            self.ack([(op,1,act,handle,0,0,0,0)], "drop-typed-"+name)
        self.bridge.close("kind3-surviving-Saved",saved_last=self.rank==5)
        self.bridge = None
        whole_audit(self,"kind3-final-eight-tables",set(),set(),reclaimed=True)
        need(self.refusals == self.rollbacks == 7, "exact kind3 denial and late-rollback denominator")
        self.session.finish()
        self.save()
        return dict(name=self.spec["name"],status="PASS_KIND3_SAVED_NARROW_NATIVE_ONLY",dtype=self.dtype,rank=self.rank,
                    frames=self.session.frames,refusals=self.refusals,bridge_checks=self.bridge_checks,
                    actual_kind3_steps=2, owned_momentum_narrow_copies=2, final_complete_reclamation=True)

def classes(branching, isolation, core):
    global B,I,CORE,need
    B,I,CORE = branching,isolation,core
    need = I.need
    I.B = B
    return (type("FamilyCase",(FamilyMixin,I.Isolation,B.Case),{}),
            type("F32Case",(F32OptimizerCase,B.Case),{}),
            type("TypedCase",(TypedOptimizerCase,B.Case),{}))
