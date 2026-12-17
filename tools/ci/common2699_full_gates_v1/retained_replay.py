#!/usr/bin/env python3
from pathlib import Path
import importlib.util
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('common2699_hosted_retained_pure_adapter', HERE / 'retained_adapter.py')
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)
if __name__ == '__main__': adapter.replay('retained').main()
