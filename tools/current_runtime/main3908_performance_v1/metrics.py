"""Actual same-process wall and waited-child CPU observations; no performance claims."""
import math
import os
import platform
import resource
import threading
import time

CPU_FIELDS = ("ru_utime", "ru_stime")
COUNT_FIELDS = ("ru_minflt", "ru_majflt", "ru_nswap", "ru_inblock", "ru_oublock",
                "ru_msgsnd", "ru_msgrcv", "ru_nsignals", "ru_nvcsw", "ru_nivcsw")
RAW_FIELDS = CPU_FIELDS + ("ru_maxrss", "ru_ixrss", "ru_idrss", "ru_isrss") + COUNT_FIELDS


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def usage(which):
    raw = resource.getrusage(which)
    result = {name: getattr(raw, name) for name in RAW_FIELDS}
    need(all(type(result[name]) is float and math.isfinite(result[name]) and result[name] >= 0
             for name in CPU_FIELDS), "finite actual CPU counters")
    need(all(type(result[name]) is int and result[name] >= 0 for name in RAW_FIELDS
             if name not in CPU_FIELDS), "actual integer resource counters")
    return result


def snapshot():
    need(threading.active_count() == 1, "one sequential measurement thread")
    wall = time.monotonic_ns()
    own = usage(resource.RUSAGE_SELF)
    children = usage(resource.RUSAGE_CHILDREN)
    need(type(wall) is int and wall >= 0, "actual integer monotonic clock")
    return dict(monotonic_ns=str(wall), self=own, waited_children=children,
                pid=os.getpid(), thread_count=threading.active_count())


def delta(before, after):
    need(set(before) == set(after) == {"monotonic_ns", "self", "waited_children", "pid", "thread_count"},
         "complete actual measurement endpoints")
    need(before["pid"] == after["pid"] and before["thread_count"] == after["thread_count"] == 1,
         "same single Python observer process throughout")
    for point in (before, after):
        need(type(point["monotonic_ns"]) is str and point["monotonic_ns"].isdecimal()
             and str(int(point["monotonic_ns"])) == point["monotonic_ns"],
             "canonical lossless integer nanosecond clock")
    elapsed = int(after["monotonic_ns"]) - int(before["monotonic_ns"])
    need(elapsed >= 0, "monotonic actual wall endpoints")
    result = dict(wall_nanoseconds=str(elapsed), wall_seconds=elapsed / 1000000000,
                  CPU_units="seconds", wall_clock="time.monotonic_ns")
    for who in ("self", "waited_children"):
        need(set(before[who]) == set(after[who]) == set(RAW_FIELDS),
             "complete raw resource fields retained")
        current = {}
        for name in CPU_FIELDS:
            left, right = before[who][name], after[who][name]
            need(type(left) is float and type(right) is float
                 and math.isfinite(left) and math.isfinite(right)
                 and 0 <= left <= right, "monotonic finite actual CPU " + who + "/" + name)
            current[name] = right - left
        for name in COUNT_FIELDS:
            left, right = before[who][name], after[who][name]
            need(type(left) is int and type(right) is int and 0 <= left <= right,
                 "monotonic complete actual count " + who + "/" + name)
            current[name] = right - left
        current["cpu_seconds"] = current["ru_utime"] + current["ru_stime"]
        current["maxrss_before"] = before[who]["ru_maxrss"]
        current["maxrss_after"] = after[who]["ru_maxrss"]
        current["maxrss_interpretation"] = "cumulative OS high-water counters; not a per-sample peak or delta"
        result[who] = current
    result["observer_plus_waited_children_cpu_seconds"] = (
        result["self"]["cpu_seconds"] + result["waited_children"]["cpu_seconds"])
    return result


def host():
    from pathlib import Path
    boot = Path("/proc/sys/kernel/random/boot_id").read_bytes()
    need(boot.endswith(b"\n") and len(boot) == 37, "actual complete Linux boot identity")
    clock = time.get_clock_info("monotonic")
    need(clock.monotonic and not clock.adjustable and clock.resolution > 0,
         "actual monotonic performance clock properties")
    return dict(system=platform.uname()._asdict(),
                python=platform.python_version(), python_implementation=platform.python_implementation(),
                boot_id=boot.decode("ascii").strip(), cpu_affinity=sorted(os.sched_getaffinity(0)),
                cpu_count=os.cpu_count(), monotonic_clock=dict(
                    implementation=clock.implementation, resolution_seconds=clock.resolution,
                    monotonic=clock.monotonic, adjustable=clock.adjustable),
                load_average=list(os.getloadavg()),
                uncontrolled_host_activity_possible=True)


def same_machine(before, after):
    keys = ("system", "python", "python_implementation", "boot_id",
            "cpu_affinity", "cpu_count", "monotonic_clock")
    need(all(before[key] == after[key] for key in keys), "same host, kernel, Python and CPU affinity")
    return True


def describe_pair(baseline, candidate):
    need(baseline["accepted"] is True and candidate["accepted"] is True,
         "ratios only for two complete accepted actual original processes")
    need(baseline["phase"] == candidate["phase"]
         and baseline["variant"] == "main3884" and candidate["variant"] == "main3908",
         "same semantic phase and exact two fixed source roles")
    same_machine(baseline["host_before"], candidate["host_before"])
    same_machine(baseline["host_before"], baseline["host_after"])
    same_machine(candidate["host_before"], candidate["host_after"])
    out = {}
    fields = (("wall_seconds",), ("self", "cpu_seconds"),
              ("waited_children", "cpu_seconds"),
              ("observer_plus_waited_children_cpu_seconds",))
    for path in fields:
        left, right = baseline["delta"], candidate["delta"]
        for name in path:
            left, right = left[name], right[name]
        need(type(left) in (int, float) and type(right) in (int, float)
             and math.isfinite(left) and math.isfinite(right) and left >= 0 and right >= 0,
             "finite actual comparison value")
        out[".".join(path)] = dict(baseline=left, candidate=right, candidate_minus_baseline=right-left,
            candidate_over_baseline=None if left == 0 else right/left,
            ratio_state="UNDEFINED_ZERO_BASELINE" if left == 0 else "OBSERVED_RATIO_ONLY")
    return dict(phase=baseline["phase"], samples_per_variant=1, comparisons=out,
        prewarm_runs=0, fixed_order_is_a_possible_confounder=True,
        statistical_significance_assessed=False, faster_conclusion=False,
        isolated_HIA_call_cost_measured=False, qualification="OBSERVATION_ONLY")
