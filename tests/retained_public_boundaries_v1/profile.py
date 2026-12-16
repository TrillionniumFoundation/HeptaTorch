"""Fixed old2504 control image; successor routes require a new reversible package."""
from pathlib import Path

ORIGINAL = Path('/data/heptatorch-26f138-recovery/native_gap/retained2478-gates-draft-v1/source/tests/rankn_strided_retain_grad_v1')
REFERENCE = Path('/data/heptatorch-26f138-recovery/native_gap/retained1908-reference-v1/actual-reference-v1/reference')
CANDIDATE = Path('/data/heptatorch-26f138-f64-autograd-retained2504-candidate01')
READER = Path('/data/heptatorch-26f138-f64ad597-retained2504-v1/source/tests/f64_autograd_retained_numerical_v1/admission.py')
READER_SHA = '997761e6a0c76ddddadb1db96c7132ea1a1b8c2454ece0689f9706eb1792aacf'
SOURCE_PACKAGE = CANDIDATE / 'source/tools/current_runtime/f64_autograd_retained_v1'
BUILD_REPORT = CANDIDATE / 'paired-v1/report.json'
BINARY = CANDIDATE / 'paired-v1/native-first/heptatorch'
SOURCE = 'f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b'
NATIVE = 'f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386'
RETAINED = 60018
LAYOUT = 60017
PROFILE = 'old2504-original-retained-routes'
PINS = {
    'native.py': 'cbd65d3480f8a2a676103290b75671348cfc2a1fb86698fd88cad32ee092d71b',
    'replay.py': '4d0f7445f9df581eb4a61c9e62986bb228fb3c2e136c4ad29098195537b16ef9',
    'controls.py': '6429b1b9466d99b506c03568edb1635223eed0b51f78cce0346c57fed460e4b3',
    'controls_v2.py': '937eda598d1696ec7d4e6056496c47ba0b2a2c39e3b44bf3037cb604807fdbde',
    'derive.py': '883ce33e152170c46e00af57c3a36dbd2da80178be6c5ce0bc70eb4054f54adf',
    'observer.py': 'f2770867aa256a6756d913bf32b9fdb3b45550f9f78fe3d4b1ad3541d9dc4b7f',
}
