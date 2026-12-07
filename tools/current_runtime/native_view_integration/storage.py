#!/usr/bin/env python3
"""Fail before starting work when complete observer streams lack headroom.

These are operational reserves, not an assertion that unrelated writers cannot
fill a shared filesystem while a child is running. All native and observer
outputs remain complete; this module never truncates or retires evidence.
"""
import os
from pathlib import Path

MIB = 1 << 20
ENTRY_NATIVE_BYTES = 512 * MIB
ENTRY_OBSERVER_BYTES = 2048 * MIB
STAGE_NATIVE_BYTES = 64 * MIB
STAGE_OBSERVER_BYTES = 128 * MIB


def requirements(separate, entry):
    native, observer = ((ENTRY_NATIVE_BYTES, ENTRY_OBSERVER_BYTES) if entry else
                        (STAGE_NATIVE_BYTES, STAGE_OBSERVER_BYTES))
    return (native, observer) if separate else (native + observer, native + observer)


def admit(native_free, observer_free, separate, entry):
    native_minimum, observer_minimum = requirements(separate, entry)
    if native_free < native_minimum or observer_free < observer_minimum:
        raise ValueError(
            "insufficient storage headroom before launching a child: "
            f"native={native_free}/{native_minimum}, "
            f"observer={observer_free}/{observer_minimum} available/required bytes; "
            "use fresh output directories on filesystems with sufficient capacity")
    return {"native_required_bytes": native_minimum,
            "observer_required_bytes": observer_minimum}


def check(native, observer, *, stage, entry=False):
    native, observer = Path(native), Path(observer)
    native_stat, observer_stat = os.statvfs(native), os.statvfs(observer)
    native_free = native_stat.f_bavail * native_stat.f_frsize
    observer_free = observer_stat.f_bavail * observer_stat.f_frsize
    separate = native.stat().st_dev != observer.stat().st_dev
    result = {"schema": "heptatorch.native-view-storage-headroom.v1", "stage": stage,
              "entry_check": entry, "native_output": str(native), "observer_output": str(observer),
              "native_free_bytes": native_free, "observer_free_bytes": observer_free,
              "separate_output_filesystems": separate,
              "native_filesystem_device": native.stat().st_dev,
              "observer_filesystem_device": observer.stat().st_dev,
              "shared_filesystem_exhaustion_still_possible": True}
    result.update(admit(native_free, observer_free, separate, entry))
    return result
