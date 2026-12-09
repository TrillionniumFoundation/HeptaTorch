"""Original Live/Replay transport with recorded resource and proc observations."""
from pathlib import Path
import resource as actual_resource
from types import MethodType

from observation_common import need, parse, regular, save_new, sha, write_new


def address_limit(raw):
    lines = [line for line in raw.decode().splitlines() if line.startswith("Max address space")]
    need(len(lines) == 1, "one complete Max address space resource row")
    values = lines[0][len("Max address space"):].split()
    need(len(values) == 3 and values[2] == "bytes", "complete address-space limit units")
    return tuple(-1 if value == "unlimited" else int(value) for value in values[:2])


class Resource:
    RLIMIT_AS = actual_resource.RLIMIT_AS
    RLIM_INFINITY = actual_resource.RLIM_INFINITY

    def __init__(self, manager):
        self.manager = manager

    def prlimit(self, pid, kind, limits=None):
        manager = self.manager
        adapter = manager.by_pid(pid)
        need(adapter.name == "resource" and kind == self.RLIMIT_AS,
             "only the original resource-session address-space limit")
        requested = None if limits is None else list(limits)
        need(requested is None or len(requested) == 2 and all(type(x) is int for x in requested),
             "complete original limit arguments")
        if manager.live:
            before = Path("/proc/%d/limits" % pid).read_bytes()
            result = (actual_resource.prlimit(pid, kind) if limits is None
                      else actual_resource.prlimit(pid, kind, tuple(limits)))
            after = Path("/proc/%d/limits" % pid).read_bytes()
            row = dict(kind="prlimit", pid=pid, resource=kind, limits=requested, result=list(result),
                       frame=adapter.frame, before=manager.blob(before), after=manager.blob(after))
            manager.emit(row)
        else:
            row = manager.consume("prlimit", pid, adapter.frame)
            need(row["resource"] == kind and row["limits"] == requested, "exact original prlimit arguments")
            before, after = manager.read_blob(row["before"]), manager.read_blob(row["after"])
            result = tuple(row["result"])
        need(tuple(result) == address_limit(before), "actual syscall returned complete previous limits")
        need(address_limit(after) == (tuple(result) if limits is None else tuple(limits)),
             "complete proc record proves actual applied address-space limit")
        return tuple(result)


class Adapter:
    def __init__(self, manager, wire, core, name, directory, image):
        self.manager, self.wire, self.core = manager, wire, core
        self.name, self.directory, self.image = name, Path(directory), Path(image)
        self.pid = core.pid
        self.finished = False
        # These are the original methods, with no rewritten assertions.
        self.run = MethodType(wire.Session.run, self)
        self.error = MethodType(wire.Session.error, self)
        self.read_constant = MethodType(wire.Session.read_constant, self)

    @property
    def frame(self):
        return self.core.s.frames if self.manager.live else self.core.at

    def exchange(self, request):
        need(not self.finished, "session remains live for exchange")
        return self.core.exchange(request)

    def owner(self):
        need(not self.finished, "session remains live for Owner capture")
        return self.core.owner()

    def poll(self):
        if self.finished:
            if self.manager.live:
                result = self.core.s.poll()
                need(result == 0, "completed actual native session remains exited zero")
            return 0
        if self.manager.live:
            result = self.core.s.poll()
            self.manager.emit(dict(kind="poll", pid=self.pid, frame=self.frame, result=result))
        else:
            result = self.manager.consume("poll", self.pid, self.frame)["result"]
        return result

    def close_input(self):
        if self.manager.live:
            return self.core.s.close_input()
        need(not self.finished, "replayed close occurs before finish")

    def finish(self):
        need(not self.finished, "one complete finish per original session")
        result = self.core.finish()
        self.finished = True
        self.manager.inputs.bind(self.image)
        if self.manager.live:
            self.manager.records[self.name]["finish"] = result
            save_new(self.directory / "adapter-finish.json", dict(name=self.name, pid=self.pid, finish=result))
        else:
            need(result == self.manager.records[self.name]["finish"], "complete original physical finish census")
        return result


class Sessions:
    def __init__(self, state, half, live, recorded=None):
        self.state, self.half, self.live = state, half, live
        self.inputs = state.inputs
        self.adapters = []
        self.records = {} if live else {row["name"]: row for row in recorded["sessions"]}
        self.events = [] if live else recorded["events"]
        self.event_at = 0
        self.resource = Resource(self)
        if not live:
            need(recorded["schema"] == "heptatorch.current-f64-tensor.sessions.v1"
                 and [row["name"] for row in recorded["sessions"]] == ["native", "parent", "resource"]
                 and recorded["native_executed"] is True,
                 "all three actual original native sessions")

    def by_pid(self, pid):
        found = [a for a in self.adapters if a.pid == pid and not a.finished]
        need(len(found) == 1, "one corresponding live original session PID")
        return found[0]

    def blob(self, raw):
        return self.state.blobs.put(raw)

    def read_blob(self, record):
        return self.state.blobs.get(record)

    def emit(self, row):
        row = dict(row, index=len(self.events))
        self.events.append(row)
        save_new(self.state.capture / "io-events" / ("event-%04d.json" % row["index"]), row)

    def consume(self, kind, pid, frame):
        need(self.event_at < len(self.events), "one recorded resource/proc/poll event remains")
        row = self.events[self.event_at]
        need(row["index"] == self.event_at and row["kind"] == kind
             and row["pid"] == pid and row["frame"] == frame,
             "exact original resource/proc/poll operation order and frame")
        saved = parse(self.inputs.bind(self.state.recorded_capture / "io-events" /
                                      ("event-%04d.json" % self.event_at)))
        need(saved == row, "complete per-event resource record")
        self.event_at += 1
        return row

    def open(self, wire, image, directory):
        directory = Path(directory).resolve()
        relative = directory.relative_to(self.state.output)
        need(len(relative.parts) == 1 and len(self.adapters) < 3, "original single-directory session role")
        name = relative.parts[0]
        need(name == ["native", "parent", "resource"][len(self.adapters)], "original session construction order")
        self.inputs.bind(image)
        image_record = self.inputs.files[str(Path(image).absolute())]
        if self.live:
            core = self.half.Live(Path(image), wire, directory, self.inputs.bind)
            self.records[name] = dict(name=name, image=image_record, pid=core.pid,
                                      directory=str(directory), finish=None)
        else:
            saved = self.records[name]
            need(image_record == saved["image"], "same complete actual native image entity")
            original = self.state.recorded_output / name
            need(saved["directory"] == str(original), "exact recorded session directory role")
            core = self.half.Replay(Path(image), wire, original, self.inputs.bind)
            need(core.pid == saved["pid"], "actual original PID agrees with complete transport")
            directory.mkdir(parents=True, exist_ok=False)
            raw = self.inputs.bind(original / "raw/transport.json")
            write_new(directory / "raw/transport.json", raw)
        adapter = Adapter(self, wire, core, name, directory, image)
        self.adapters.append(adapter)
        return adapter

    def status(self, pid):
        adapter = self.by_pid(pid)
        need(adapter.name == "resource", "original resource-session proc status")
        if self.live:
            raw = Path("/proc/%d/status" % pid).read_bytes()
            self.emit(dict(kind="status", pid=pid, frame=adapter.frame, data=self.blob(raw)))
        else:
            row = self.consume("status", pid, adapter.frame)
            raw = self.read_blob(row["data"])
        values = dict(line.split(":", 1) for line in raw.decode().splitlines() if ":" in line)
        need(int(values["Pid"].strip()) == pid and int(values["Tgid"].strip()) == pid
             and values["VmSize"].split()[-1] == "kB", "complete original native proc status entity")
        return raw.decode()

    def finish(self):
        need(len(self.adapters) == 3 and all(a.finished for a in self.adapters),
             "all original native sessions and complete EOFs finished")
        need([e["kind"] for e in self.events] == ["prlimit", "status", "prlimit", "poll", "prlimit"],
             "entire original bounded-memory operation sequence")
        query, _, applied, poll, restored = self.events
        need(query["limits"] is None and poll["result"] is None
             and restored["limits"] == query["result"]
             and restored["result"] == applied["limits"], "original address-space limit was restored")
        if not self.live:
            need(self.event_at == len(self.events), "all resource, status and poll events consumed")
        return dict(schema="heptatorch.current-f64-tensor.sessions.v1",
                    sessions=[self.records[name] for name in ["native", "parent", "resource"]],
                    events=self.events, native_executed=True)
