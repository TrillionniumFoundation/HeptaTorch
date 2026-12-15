#!/usr/bin/env python3
"""Re-read every original2394 build input and output before admitting its first ELF."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys


def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    here=Path(__file__).resolve().parent
    path=here/'admission.py'
    spec=importlib.util.spec_from_file_location('strided2394_image_admission',path)
    image=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(image)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--build-report',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    image.arguments(parser)
    args=parser.parse_args()
    image.configure(args)
    proof=image.bind(args.binary,args.build_report)
    result=dict(schema='heptatorch.strided-autograd2394.complete-image-admission.v1',
        status='PASS_COMPLETE_STRIDED2394_IMAGE_ADMISSION',build=proof,
        complete_producers={str(p):image.identity(p) for p in image.producer_paths()},
        cli_source=image.identity(__file__),actual_torch_executed=False,native_executed=False,
        native_strided_autograd_qualified=False,full_pytorch_rewrite_complete=False)
    with args.output.open('x') as stream:
        json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
    print(json.dumps(dict(status=result['status'],native_functions=proof['functions'],
        complete_files_rechecked=proof['complete_files_rechecked'],counts=proof['counts'])))


if __name__=='__main__':
    main()
