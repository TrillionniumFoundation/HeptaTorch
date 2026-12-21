"""Shared finite Module scenarios; every Tensor update uses the selected backend."""
from collections import OrderedDict
import gc
import traceback

CASE_NAMES = (
    "registration", "tied-ordered-copy", "self-copy", "empty-copy", "identical-alias",
    "noncontiguous-destination", "overlap-refusal", "earlier-write-after-shape-error",
    "strict-false-shape-error", "missing-unexpected", "none-nonpersistent",
    "assign-tensor", "assign-parameter", "legacy-scalar", "extra-and-hooks",
    "state-alias-lifetime", "zero-grad-held", "saved-version-invalidated",
    "cross-owner-cast", "copy-without-no-grad", "wrong-shape-direct",
    "cast-float32", "cast-bool", "cast-int64", "cast-float64", "cast-float16",
    "cast-bfloat16",
)
DTYPES = ("float32", "bool", "int64", "float64", "float16", "bfloat16")


def scenario(B, name):
    if name not in CASE_NAMES:
        raise ValueError("unknown fixed Module scenario")
    M, P = B.nn.Module, B.nn.Parameter
    facts, assertions, errors = {}, [], []
    def need(ok, label):
        if not ok:
            raise ValueError("Module scenario " + name + ": " + label)
        assertions.append(dict(label=label, passed=True))
    def snap(label, value):
        fact = B.snapshot(value)
        facts[label] = fact
        return fact
    def fail(call, label):
        try:
            call()
        except Exception as error:
            record = dict(label=label, type=type(error).__name__, text=str(error),
                          traceback=traceback.format_exc(), args=repr(error.args),
                          notes=list(getattr(error, "__notes__", ())))
            if hasattr(error, "status"):
                record["native_status"] = error.status
                record["native_opcodes"] = list(error.opcodes)
            errors.append(record)
            need(isinstance(error, RuntimeError), label + " is a RuntimeError")
            return error
        raise ValueError("expected actual refusal: " + label)
    def parameter(data=(1.0, -0.0), shape=(2,), dtype="float32", grad=True):
        return P(B.tensor(list(data), shape, dtype), requires_grad=grad)
    def unchanged_identity(before, after, label):
        need(before["tensor_identity"] == after["tensor_identity"] and
             before["storage_identity"] == after["storage_identity"],
             label + " preserves destination Tensor and Storage")
    m = M()
    if name == "registration":
        m.a = parameter(); m.tied = m.a
        child = M(); child.p = parameter((2.0,), (1,))
        m.child = child; m.shared = child
        m.register_parameter("absent", None)
        m.register_buffer("persist", B.tensor([3], (1,), "int64"))
        m.register_buffer("scratch", B.tensor([4], (1,), "int64"), persistent=False)
        state = m.state_dict()
        facts["names"] = [n for n, p in m.named_parameters()]
        facts["all_names"] = [n for n, p in m.named_parameters(remove_duplicate=False)]
        facts["state_keys"] = list(state)
        facts["metadata"] = dict(state._metadata)
        need(facts["names"] == ["a", "child.p"] and
             facts["all_names"] == ["a", "tied", "child.p", "shared.p"],
             "all and unique tied registration orders")
        need(list(state) == ["a", "tied", "persist", "child.p", "shared.p"],
             "None and nonpersistent state excluded")
        for key, value in state.items():
            snap(key, value)
        facts["alias"] = B.same_storage(state["a"], m.a)
        need(facts["alias"] and state["a"] is not m.a and not state["a"].requires_grad,
             "detached state shares native storage")
    elif name == "tied-ordered-copy":
        m.a = parameter(); m.b = m.a
        before = snap("before", m.a)
        result = m.load_state_dict(OrderedDict((
            ("a", B.tensor([7.0, -0.0], (2,), "float32")),
            ("b", B.tensor([-3.0, 5.0], (2,), "float32")))))
        after = snap("after", m.a)
        unchanged_identity(before, after, "tied load")
        need(m.a is m.b and after["version"] - before["version"] == 2,
             "each registered tied key increments the one shared Version")
        facts["delta"] = after["version"] - before["version"]
        facts["incompatible"] = [result.missing_keys, result.unexpected_keys]
    elif name in ("self-copy", "empty-copy", "identical-alias"):
        empty = name == "empty-copy"
        m.p = parameter((), (0, 2)) if empty else parameter()
        before = snap("before", m.p)
        source = m.p if name == "self-copy" else m.p.detach()
        m.load_state_dict({"p": source})
        after = snap("after", m.p)
        unchanged_identity(before, after, name)
        need(after["version"] == before["version"] + 1 and after["requires_grad"],
             "successful self, empty or identical alias copy still bumps Version")
        facts["delta"] = after["version"] - before["version"]
        snap("source_after", source)
    elif name == "noncontiguous-destination":
        base = B.tensor([1., 2., 3., 4., 5., 6.], (2, 3), "float32")
        m.p = P(base.as_strided((3, 2), (1, 3)), requires_grad=True)
        before = snap("before", m.p)
        m.load_state_dict({"p": B.tensor([-0., 9., 8., 7., 6., 5.], (3, 2), "float32")})
        after = snap("after", m.p)
        snap("base_after", base)
        unchanged_identity(before, after, name)
        need(after["strides"] == [1, 3] and after["version"] == before["version"] + 1,
             "logical copy preserves the destination noncontiguous layout")
        facts["delta"] = after["version"] - before["version"]
    elif name == "overlap-refusal":
        base = B.tensor([1., 2., 3., 4.], (4,), "float32")
        m.p = P(base.as_strided((3,), (1,), 1), requires_grad=True)
        source = base.as_strided((3,), (1,), 0)
        before = snap("before", m.p); snap("base_before", base)
        fail(lambda: m.load_state_dict({"p": source}), "overlapping distinct aliases")
        after = snap("after", m.p); snap("base_after", base)
        unchanged_identity(before, after, name)
        facts["delta"] = after["version"] - before["version"]
    elif name in ("earlier-write-after-shape-error", "strict-false-shape-error"):
        m.a = parameter(); m.b = parameter((4.,), (1,))
        before = snap("before", m.a); before_b = snap("before_b", m.b)
        fail(lambda: m.load_state_dict(OrderedDict((
            ("a", B.tensor([-0., 7.], (2,), "float32")),
            ("b", B.tensor([9., 8.], (2,), "float32")))),
            strict=name != "strict-false-shape-error"), "shape error after first key")
        after = snap("after", m.a); after_b = snap("after_b", m.b)
        need(after["version"] == before["version"] + 1 and
             after_b["logical_hex"] == before_b["logical_hex"],
             "earlier successful key remains written after later shape refusal")
        facts["delta"] = after["version"] - before["version"]
        facts["delta_b"] = after_b["version"] - before_b["version"]
    elif name == "missing-unexpected":
        m.a = parameter(); m.b = parameter((4.,), (1,))
        result = m.load_state_dict({"a": B.tensor([5., -0.], (2,), "float32"),
            "unused": B.tensor([1.], (1,), "float32")}, strict=False)
        facts["incompatible"] = [result.missing_keys, result.unexpected_keys]
        need(facts["incompatible"] == [["b"], ["unused"]], "strictFalse only relaxes missing/unexpected")
        snap("after_a", m.a); snap("after_b", m.b)
        fail(lambda: m.load_state_dict({}, strict=True), "strict missing keys")
    elif name == "none-nonpersistent":
        m.register_parameter("absent", None); m.register_buffer("none", None)
        m.register_buffer("scratch", B.tensor([1.], (1,), "float32"), persistent=False)
        result = m.load_state_dict({"absent": B.tensor([2.], (1,), "float32"),
            "none": B.tensor([3.], (1,), "float32"),
            "scratch": B.tensor([4.], (1,), "float32")}, strict=False)
        facts["incompatible"] = [result.missing_keys, result.unexpected_keys]
        facts["state_keys"] = list(m.state_dict())
        need(facts["incompatible"] == [[], ["absent", "none", "scratch"]] and
             not facts["state_keys"], "None and nonpersistent keys remain unexpected")
        snap("scratch", m.scratch)
    elif name in ("assign-tensor", "assign-parameter"):
        m.p = parameter(grad=False)
        old = m.p; snap("old", old)
        incoming = B.tensor([5., -0.], (2,), "float64", requires_grad=True)
        if name == "assign-parameter":
            incoming = P(incoming, requires_grad=True)
        before = snap("incoming_before", incoming)
        m.load_state_dict({"p": incoming}, assign=True)
        after = snap("after", m.p); snap("incoming_after", incoming)
        facts["replaced"] = m.p is not old
        facts["same_parameter"] = m.p is incoming
        facts["alias"] = B.same_storage(m.p, incoming)
        need(facts["replaced"] and facts["alias"] and not m.p.requires_grad
             and after["dtype"] == "float64", "assign uses checkpoint dtype and destination requires-grad")
        need(facts["same_parameter"] == (name == "assign-parameter"), "Parameter assignment identity")
        facts["delta"] = after["version"] - before["version"]
    elif name == "legacy-scalar":
        m.p = parameter((1.,), ())
        before = snap("before", m.p)
        m.load_state_dict({"p": B.tensor([-0.], (1,), "float64")})
        after = snap("after", m.p)
        need(after["shape"] == [] and after["version"] == before["version"] + 1,
             "pinned legacy shape(1) to scalar convention")
        facts["delta"] = after["version"] - before["version"]
    elif name == "extra-and-hooks":
        class Extra(M):
            def __init__(self):
                super().__init__(); self.p = parameter(); self.extra = {"step": 3}
            def get_extra_state(self): return dict(self.extra)
            def set_extra_state(self, state): self.extra = dict(state)
        m = Extra(); events = []
        def state_pre(module, prefix, keep_vars): events.append(["state-pre", prefix, keep_vars])
        def state_post(module, state, prefix, metadata): events.append(["state-post", prefix, dict(metadata)])
        handles = [m.register_state_dict_pre_hook(state_pre), m.register_state_dict_post_hook(state_post)]
        state = m.state_dict()
        def pre(module, values, prefix, metadata, strict, missing, unexpected, errors):
            events.append(["load-pre", prefix, dict(metadata), strict])
        def post(module, incompatible):
            events.append(["load-post", list(incompatible.missing_keys), list(incompatible.unexpected_keys)])
            incompatible.missing_keys.clear(); incompatible.unexpected_keys.clear()
        handles += [m.register_load_state_dict_pre_hook(pre), m.register_load_state_dict_post_hook(post)]
        state["_extra_state"] = {"step": 5}
        del state["p"]
        result = m.load_state_dict(state)
        facts["events"], facts["extra"] = events, m.extra
        need(not result.missing_keys and not result.unexpected_keys and m.extra == {"step": 5},
             "extra state and post hook mutation of exact missing-key lists")
        for handle in handles: handle.remove()
        facts["removed"] = all(not getattr(m, name) for name in (
            "_state_dict_pre_hooks", "_state_dict_hooks", "_load_state_dict_pre_hooks", "_load_state_dict_post_hooks"))
        need(facts["removed"], "all four removable hook handles")
    elif name == "state-alias-lifetime":
        m.p = parameter()
        state = m.state_dict(); before = snap("before", state["p"])
        del m.p; del m; gc.collect(); B.collect()
        after = snap("after", state["p"])
        unchanged_identity(before, after, "state after parent destruction")
        need(before["logical_hex"] == after["logical_hex"], "state alias owns live native data")
    elif name == "zero-grad-held":
        m.p = parameter((2., -3.))
        y = m.p.square().sum(); y.backward()
        held = m.p.grad; before = snap("grad_before", held)
        m.zero_grad(set_to_none=False)
        current = m.p.grad
        after = snap("grad_after", current); snap("held_after_zero", held)
        need(B.same_storage(current, held) and before["tensor_identity"] == after["tensor_identity"],
             "in-place zero preserves the canonical held gradient")
        m.zero_grad(set_to_none=True)
        need(m.p.grad is None, "None clears the leaf gradient slot")
        snap("held_after_none", held)
        facts["none"] = True
    elif name == "saved-version-invalidated":
        m.p = parameter((2., -3.))
        y = m.p.square().sum()
        before = snap("before", m.p)
        m.load_state_dict(m.state_dict())
        after = snap("after", m.p)
        need(after["version"] == before["version"] + 1, "self state load increments Saved version")
        error = fail(lambda: y.backward(), "Saved version mismatch")
        if B.kind == "native":
            need(getattr(error, "status", None) == 6, "original exact stale Saved status6")
        facts["delta"] = after["version"] - before["version"]
    elif name == "cross-owner-cast":
        m.p = parameter()
        incoming = B.foreign_tensor([7.25, -0.], (2,), "float64")
        snap("incoming_before", incoming); before = snap("before", m.p)
        m.load_state_dict({"p": incoming})
        after = snap("after", m.p); snap("incoming_after", incoming)
        unchanged_identity(before, after, name)
        need(after["version"] == before["version"] + 1, "one destination commit across Owners")
        facts["delta"] = after["version"] - before["version"]
    elif name == "copy-without-no-grad":
        m.p = parameter()
        before = snap("before", m.p)
        fail(lambda: B.copy_without_no_grad(m.p, B.tensor([3., 4.], (2,), "float32")),
             "grad leaf copy without explicit no-grad")
        after = snap("after", m.p)
        need(before["logical_hex"] == after["logical_hex"] and before["version"] == after["version"],
             "no-grad refusal is before any destination mutation")
    elif name == "wrong-shape-direct":
        m.p = parameter()
        before = snap("before", m.p)
        fail(lambda: B.copy_no_grad(m.p, B.tensor([2., 3., 4.], (3,), "float32")), "incompatible direct copy shape")
        after = snap("after", m.p)
        need(before["logical_hex"] == after["logical_hex"] and before["version"] == after["version"],
             "wrong shape has no write or Version increment")
    elif name.startswith("cast-"):
        dtype = name[5:]
        need(dtype in DTYPES, "one original typed dtype")
        floating = dtype != "bool" and dtype != "int64"
        m.p = parameter((1., 2.), (2,), dtype, floating)
        before = snap("before", m.p)
        m.load_state_dict({"p": B.tensor([-0., 7.25], (2,), "float64")})
        after = snap("after", m.p)
        unchanged_identity(before, after, name)
        need(after["dtype"] == dtype and after["requires_grad"] == floating
             and after["version"] == before["version"] + 1,
             "native dtype conversion followed by one original-storage commit")
        facts["delta"] = after["version"] - before["version"]
    else:
        raise AssertionError("unhandled fixed scenario")
    return dict(id=name, facts=facts, assertions=assertions, errors=errors,
        status="PASS_FINITE_ACTUAL_MODULE_SCENARIO", backend=B.kind)


def comparison_view(row):
    """Exclude process-local identities, retain every portable data/Version relation."""
    def value(item):
        if type(item) is list:
            return [value(x) for x in item]
        if type(item) is dict:
            if "logical_hex" in item:
                return {key:item[key] for key in ("dtype", "shape", "strides", "numel",
                    "offset", "requires_grad", "leaf", "logical_hex")}
            return {key:value(x) for key,x in item.items()}
        return item
    return dict(id=row["id"], facts=value(row["facts"]),
                assertions=[x["label"] for x in row["assertions"]
                            if x["label"] != "original exact stale Saved status6"],
                refusal_labels=[x["label"] for x in row["errors"]])
