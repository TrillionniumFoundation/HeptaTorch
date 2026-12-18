"""Bind the empty-gradient observer to both whole3271 cold builds and every producer."""
import json,sys
from pathlib import Path
import binding
HERE=Path(__file__).resolve().parent
COLD=HERE.parent/'training_rankn3271_shared_v1'
_args=None
binding.read(COLD/'derive.py','3301631596ba63ee6bf156fc26345a685abde8db361bbe404f16ef60908554a6')
binding.load(COLD/'derive.py','derive')
binding.read(COLD/'binding.py','3f4071527f7c6e19c68264e7dcc0601d97f83513b211499336ba09136e30ad04')
cold=binding.load(COLD/'binding.py','empty48_complete3271_cold_binding')
cold.native_admission().validate_inverse()
binding.need(cold.SOURCE==binding.SOURCE and cold.ROOT==binding.ROOT and cold.SUCCESSOR_HERE==COLD,
             'same real complete3271 candidate and original producer roots')
def arguments(parser):
 cold.arguments(parser)
 parser.add_argument('--native-source-lock-sha256',required=True)
 return parser
def configure(args):
 global _args
 _args=cold.configure(args)
 binding.source_admit(args.native_source_lock_sha256)
 return args
def source_paths():
 binding.need(_args is not None,'explicit whole candidate arguments required')
 paths,_=binding.source_admit(_args.native_source_lock_sha256)
 return sorted(set(paths)|set(cold.source_paths()),key=str)
def capture_map():
 paths=source_paths()
 return {'source-%04d/%s'%(i,path.name):str(path) for i,path in enumerate(paths)}
def bind(args):
 configure(args)
 observed=cold.profile(args)
 result=cold.bind(args)
 binding.need(result['source_sha256']==binding.SOURCE and result['native_sha256']==observed['native_first']['ELF']['sha256'],
              'entire actually observed3271 ELF, never a predecessor')
 result['empty48_complete_native_source_population']=binding.census(source_paths())
 return result
binding.arguments=arguments
binding.configure=configure
binding.source_paths=source_paths
binding.capture_map=capture_map
binding.bind=bind
