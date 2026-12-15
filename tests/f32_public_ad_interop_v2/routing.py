"""Route physical requests only; retain every original906 numerical and whole-Owner predicate."""
import inspect
import marshal

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "43ab135ea25204ebf9572a99d09fdbfaaa4a980606661619c98c4d20c13e45bf"
_admission_spec = importlib.util.spec_from_file_location("f32_public_interop_complete_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

plan = admission.load(HERE / "plan.py", "f32_public_interop_complete_plan",
                      "0e68e9913aa8c1295d69406e78453251fee5a8bb459a2e370193db81adb9fa39")
_original_path = ROOT / "tests/rankn_triangle_autograd_v1/native.py"
_replay_path = ROOT / "tests/rankn_triangle_autograd_v1/replay.py"
original = admission.load(_original_path, "f32_public_interop_unmodified_native",
                          admission.ORIGINAL_PINS[_original_path.relative_to(ROOT).as_posix()])
original_replay = admission.load(_replay_path, "f32_public_interop_unmodified_replay",
                                admission.ORIGINAL_PINS[_replay_path.relative_to(ROOT).as_posix()])


def predicate_census():
    """Bind the actual unmodified callable CodeTypes, including transport and physical decoding."""
    modules = dict(
        native=original, original_replay=original_replay,
        replay_native=original_replay.native,
        transport_runner=original.s, wire=original.s.wire,
        process_transport=original.s.wire.transport,
        physical_decoder=original.observer, physical_primitives=original.observer.base,
        legacy_view_decoder=original.s.observer, exact_reference_reader=original.reader,
        exact_recipes=original.cases, owner_cas=original_replay.cas)
    result = {}
    for label, module in modules.items():
        path = Path(module.__file__).resolve(strict=True)
        relative = path.relative_to(ROOT).as_posix()
        raw = path.read_bytes()
        admission.need(admission.sha(raw) == admission.ORIGINAL_PINS[relative],
                       "whole actual predicate module: " + relative)
        functions = {}
        for name, value in vars(module).items():
            if inspect.isfunction(value) and value.__module__ == module.__name__:
                functions[name] = admission.sha(marshal.dumps(value.__code__))
            elif inspect.isclass(value) and value.__module__ == module.__name__:
                for method_name, method in vars(value).items():
                    if isinstance(method, (classmethod, staticmethod)):
                        method = method.__func__
                    if inspect.isfunction(method):
                        functions[name + "." + method_name] = admission.sha(marshal.dumps(method.__code__))
        admission.need(bool(functions), "nonempty complete original callable census")
        result[label] = dict(path=relative, source_sha256=admission.sha(raw), callables=functions)
    return result


class Routing:
    """One request mapping shared by live execution and complete physical replay.

    Actual response headers are returned untouched. The inherited transport checks
    their real opcodes against the mapped physical requests. The unchanged original
    execute/gradient/state functions consume real values, never synthetic replies.
    """

    def route_initialize(self):
        self.route_active = None
        self.route_finished = []

    def begin_case(self, row, schedule):
        admission.need(self.route_active is None, "previous complete case route is finished")
        admission.need(tuple(schedule) in plan.SCHEDULES and isinstance(row["id"], str),
                       "declared entire original case and ordered entry schedule")
        self.route_active = dict(id=row["id"], schedule=list(schedule),
            backward=[], gradient_getters=[], getter_sources=None)

    def end_case(self):
        active = self.route_active
        admission.need(active is not None and len(active["backward"]) == 4
                       and len(active["gradient_getters"]) == 5,
                       "all four backwards and all five complete gradient-read groups routed")
        admission.need([row["index"] for row in active["backward"]] == list(range(4)),
                       "original four backward order")
        schedule = active["schedule"]
        admission.need([row["entry"] for row in active["backward"]] == schedule + schedule[:1]
                       and [row["retain_graph"] for row in active["backward"]] == [1, 1, 0, 0],
                       "same graph through all three public entries in the declared order")
        sources = active.pop("getter_sources")
        admission.need(bool(sources) and all(row["sources"] == sources for row in active["gradient_getters"]),
                       "all public gradient reads address the same complete original graph")
        result = dict(active)
        self.route_finished.append(result)
        self.route_active = None
        return result

    def call(self, commands, label, status=0):
        physical = list(commands)
        active = self.route_active
        event = None
        if active is not None:
            prefix = active["id"]
            backward_labels = [prefix + f":backward-{i}" for i in range(4)]
            getter_labels = [prefix + ":initial-gradients:get"] + [
                prefix + f":backward-{i}:gradients:get" for i in range(4)]
            if label in backward_labels:
                index = backward_labels.index(label)
                admission.need(status == 0 and index == len(active["backward"])
                               and len(physical) == 1 and len(physical[0]) == 4
                               and physical[0][0] == 57
                               and physical[0][3] == (1 if index < 2 else 0),
                               "exact unchanged successful original backward request and order")
                _, target, seed, keep = physical[0]
                entry = active["schedule"][index % 3]
                admission.need(isinstance(target, int) and target > 0
                               and isinstance(seed, int) and seed > 0,
                               "actual positive public output and seed handles")
                if active["backward"]:
                    admission.need((target, seed) ==
                                   (active["backward"][0]["target"], active["backward"][0]["seed"]),
                                   "every selected public entry acts on the same actual graph and seed")
                if entry != 57:
                    physical = [(entry, 2, 1, target, seed, keep, 0, 0)]
                event = ("backward", dict(index=index, entry=entry, target=target, seed=seed,
                                          retain_graph=keep, physical_request=list(physical[0])))
            elif label in getter_labels:
                index = getter_labels.index(label)
                admission.need(status == 0 and index == len(active["gradient_getters"])
                               and len(physical) > 0 and len(physical) % 2 == 0,
                               "exact complete original gradient-read group order")
                sources, entries = [], []
                for at in range(0, len(physical), 2):
                    presence, getter = physical[at:at + 2]
                    admission.need(len(presence) == len(getter) == 2
                                   and presence[0] == 59 and getter[0] == 91
                                   and presence[1] == getter[1] and presence[1] > 0,
                                   "unchanged paired original presence and public getter requests")
                    source = getter[1]
                    entry = active["schedule"][(index + at // 2) % 3]
                    if entry != 57:
                        physical[at + 1] = (entry, 2, 2, source, 0, 0, 0, 0)
                    sources.append(source)
                    entries.append(entry)
                admission.need(len(set(sources)) == len(sources), "complete original unique graph getters")
                if active["getter_sources"] is None:
                    active["getter_sources"] = sources
                admission.need(sources == active["getter_sources"], "same exact graph handles in every getter round")
                event = ("gradient_getters", dict(index=index, sources=sources, entries=entries,
                    physical_requests=[list(command) for command in physical]))
            else:
                admission.need(not any(command[0] in (57, 91) for command in physical),
                               "no hidden unrouted backward or gradient getter within an original case")
        replies = super().call(physical, label, status=status)
        if event is not None:
            kind, row = event
            row["frame"] = self.calls
            if kind == "gradient_getters":
                row["actual_gradient_handles"] = [reply["value"] for reply in replies[1::2]]
            active[kind].append(row)
        return replies


class Runner(Routing, original.Runner):
    def __init__(self, runtime, output, owner_cas=False):
        self.route_initialize()
        super().__init__(runtime, output, owner_cas=owner_cas)


class Replay(Routing, original_replay.Replay):
    def __init__(self, directory, build):
        self.route_initialize()
        super().__init__(directory, build)
