"""Explicit frozen parent and clone-retained image identities; no guessed routing."""
from pathlib import Path

ORIGINAL = Path('/data/heptatorch-26f138-recovery/native_gap/retained2478-gates-draft-v1/source/tests/rankn_strided_retain_grad_v1')
BOUNDARY = Path('/data/heptatorch-26f138-native-retained-public-boundaries2611-v1/source/tests/retained_public_boundaries_unified_v1')
REFERENCE_SOURCE = Path('/data/heptatorch-26f138-native-clone-retained720-v1/source')
REFERENCE = Path('/data/heptatorch-26f138-native-clone-retained720-v1/actual-reference-v1/reference')
PARENT = Path('/data/heptatorch-26f138-unified-native-envelope2611-candidate02')
PARENT_READER = Path('/data/heptatorch-26f138-unified-native-envelope2611-reader-v2/source/tests/unified_native_envelope_build_v1/recheck.py')
PARENT_READER_SHA = '8ff5804412db9dd4dc77508c940bf23ecde62a932c3cb5ae06e2fa7cdf5c22e3'
PARENT_SOURCE = '46ec791293fafe7e96aa8bc8894a1caec8e9d8ab70334d18c86633cee8bdc8c0'
PARENT_NATIVE = '499f880d7d61bcc81c8410aba3278f8b5e9b9ca871a24de9aedbbf28e38365c5'
CANDIDATE = Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01')
SOURCE_PACKAGE = Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tools/current_runtime/unified_sqrt_l9_build_v1')
BUILD = Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/paired-v1/report.json')
BINARY = Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/paired-v1/native-first/heptatorch')
SOURCE = '7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'
NATIVE = '631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'
POPULATION = '4d25bc8923c72222551e17e350133247acf0a0609724b8aefa26b186b431c8c0'
CLONE = 60020
RETAINED = 60025

BUILD_PARENT = Path('/data/heptatorch-26f138-clone-retained2622-candidate01')
BUILD_PARENT_SOURCE = '772c108c414f4a4af8cf5925a77630a407720661d9b108bea4e04b6adead934f'
BUILD_PARENT_NATIVE = 'b89b7b35802c9e1464dffb2bcc8c9ac64dac6dea761175660d9159d3b6476d40'
BUILD_PARENT_READER = Path(__file__).resolve().parent / 'parent-build-reader/recheck.py'
BUILD_PARENT_READER_SHA = '60bdf1cece2791d7c3420909984eea84559dbba347988e746779e7a70eadddd3'

COMMON_READER = Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_build_v1/recheck.py')
COMMON_READER_SHA = '7e8ce04c71d4a041c1f2cb5138edb89acce8f3da4837dbe99ba7c87699e23cd5'
COMMON_READER_COUNTS = {'native_products': 320, 'native_processes': 104, 'coordinator_processes': 4}
