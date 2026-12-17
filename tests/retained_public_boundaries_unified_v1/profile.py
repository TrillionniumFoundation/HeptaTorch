"""Fixed unified2611 control image; all original lifetime and error predicates unchanged."""
from pathlib import Path
import importlib.util
_derivation_path = Path(__file__).with_name("derive.py")
_spec = importlib.util.spec_from_file_location("unified2611_boundary_whole_inverse", _derivation_path)
_derivation = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_derivation)
COMPLETE_ORIGINAL_GATE_INVERSE = _derivation.verify()

ORIGINAL = Path('/data/heptatorch-26f138-recovery/native_gap/retained2478-gates-draft-v1/source/tests/rankn_strided_retain_grad_v1')
REFERENCE = Path('/data/heptatorch-26f138-recovery/native_gap/retained1908-reference-v1/actual-reference-v1/reference')
CANDIDATE = Path('/data/heptatorch-26f138-unified-native-envelope2611-candidate02')
READER = Path('/data/heptatorch-26f138-unified-native-envelope2611-reader-v2/source/tests/unified_native_envelope_build_v1/recheck.py')
READER_SHA = '8ff5804412db9dd4dc77508c940bf23ecde62a932c3cb5ae06e2fa7cdf5c22e3'
SOURCE_PACKAGE = CANDIDATE / 'source/tools/current_runtime/unified_native_envelope_build_v1'
BUILD_REPORT = CANDIDATE / 'paired-v1/report.json'
BINARY = CANDIDATE / 'paired-v1/native-first/heptatorch'
SOURCE = '46ec791293fafe7e96aa8bc8894a1caec8e9d8ab70334d18c86633cee8bdc8c0'
NATIVE = '499f880d7d61bcc81c8410aba3278f8b5e9b9ca871a24de9aedbbf28e38365c5'
RETAINED = 60024
LAYOUT = 60021
PROFILE = 'unified2611-retained60024-layout60021'
PINS = {
    'native.py': 'cbd65d3480f8a2a676103290b75671348cfc2a1fb86698fd88cad32ee092d71b',
    'replay.py': '4d0f7445f9df581eb4a61c9e62986bb228fb3c2e136c4ad29098195537b16ef9',
    'controls.py': '6429b1b9466d99b506c03568edb1635223eed0b51f78cce0346c57fed460e4b3',
    'controls_v2.py': '937eda598d1696ec7d4e6056496c47ba0b2a2c39e3b44bf3037cb604807fdbde',
    'derive.py': '883ce33e152170c46e00af57c3a36dbd2da80178be6c5ce0bc70eb4054f54adf',
    'observer.py': 'f2770867aa256a6756d913bf32b9fdb3b45550f9f78fe3d4b1ad3541d9dc4b7f',
}
