#!/usr/bin/env python3
"""Call one complete immutable collector with an explicit new physical profile."""
import hashlib
import importlib.util
from pathlib import Path
PROFILE_PATH = '__PROFILE_PATH__'
PROFILE_SHA = '__PROFILE_SHA__'
COLLECTOR_PATH = '__COLLECTOR_PATH__'
COLLECTOR_SHA = '__COLLECTOR_SHA__'
path = Path(COLLECTOR_PATH).resolve(strict=True)
raw = path.read_bytes()
if hashlib.sha256(raw).hexdigest() != COLLECTOR_SHA:
    raise ValueError('whole immutable actual collector')
spec = importlib.util.spec_from_file_location('retained48_actual_complete_collector', path)
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)
if Path(collector.__file__).resolve(strict=True) != path:
    raise ValueError('actual collector keeps its complete physical file')
raise SystemExit(collector.main(PROFILE_PATH, PROFILE_SHA))
