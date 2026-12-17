#!/usr/bin/env python3
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import common
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 q=common.reference_admit(a.output)
 print(q["status"],flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
