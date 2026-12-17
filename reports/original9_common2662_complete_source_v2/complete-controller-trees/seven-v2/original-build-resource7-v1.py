"""Use the same counted common2662 migration for the complete resource7 wrapper."""
import importlib.util
from pathlib import Path
path=Path('/home/agent/heptatorch-port-six-original-groups-r3.py')
spec=importlib.util.spec_from_file_location('original9_complete_resource7_port',path)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
module.GROUPS=['resource7'];module.CASES['resource7']=7
module.main()
