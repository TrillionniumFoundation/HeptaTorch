"""Run the complete original33+12+1+2 F64 gate on the explicitly admitted2019 image."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tests"))
from common2019_f64_fixture_v1.adapter import current_reader,original_main
CURRENT_SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
CURRENT_IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
if __name__=="__main__":raise SystemExit(original_main())
