#!/usr/bin/env python3
from pathlib import Path
import importlib.util
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('common2699_hosted_logical_driver', HERE / 'driver.py')
driver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver)
globals().update(driver.native('logical'))
if __name__ == '__main__': main()
