"""Unchanged original public224 startup/final resource reserve predicates."""
from pathlib import Path
import shutil
import common

def resources(where, *, initial):
    disk = shutil.disk_usage(where).free
    memory = [int(line.split()[1])*1024 for line in Path('/proc/meminfo').read_text().splitlines()
              if line.startswith('MemAvailable:')]
    common.need(len(memory) == 1, 'actual MemAvailable resource source')
    floor_disk = 22*(1 << 30) if initial else 2*(1 << 30)
    floor_memory = (3 if initial else 2)*(1 << 30)
    common.need(disk >= floor_disk and memory[0] >= floor_memory, 'unchanged original public-gate startup/final resource reserves')
    return dict(disk_free=disk, memory_available=memory[0], disk_floor=floor_disk, memory_floor=floor_memory)

