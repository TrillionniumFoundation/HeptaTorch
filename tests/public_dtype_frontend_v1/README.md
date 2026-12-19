# Native dtype objects through the HeptaTorch package

This source adds `heptatorch.values.load_dtype` and `heptatorch.values.pickle_context`. They use the existing HIA dtype/property/name implementation and the original CPython C adapters for allocation, descriptors, call transport and ownership.

## Runtime admission

The repository profile is pending. The dedicated workflow runs the complete original 27-step dtype workflow at commit `670904d2fa16aa29a18d986ae4f2b7d1a0842bf4`, including both fresh cold chains and the independent original reader. The source-owned installer verifies every original input byte and mode, takes all three binary identities from the complete successful reports, and installs a fresh `heptatorch` package below that fixed checkout. The repository package remains unchanged.

No caller-supplied image or adapter hashes are accepted. The package-owned profile fixes the HIA library and both host adapters. Loading verifies all three complete files, the original sources and the profile before and after the actual original bridge call.

## Use the installed package

Run in the admitted checkout with CPython 3.12 on Linux x86_64:

```python
from pathlib import Path
import pickle
from heptatorch import values

dtypes = values.load_dtype(
    Path('/absolute/path/to/original-application/first'),
    receipts=Path('/absolute/path/to/a-new-session'),
)
assert dtypes.float32 is dtypes.float
assert dtypes.float32.itemsize == 4
assert dtypes.promote_types(dtypes.float32, dtypes.float64) is dtypes.float64

with values.pickle_context(dtypes):
    payload = pickle.dumps(dtypes.float32, protocol=5)
    assert pickle.loads(payload) is dtypes.float32
```

The receipt directory contains the original two binary journals and native-close receipt. The full public admission is a sibling file `<directory>.public-loader.json`, preserving the exact original lifetime-directory inventories.

Values, types, descriptors and bound methods retain the original native graph across function returns. The complete original four surviving-owner tests check this path. There is no global namespace cache. Releasing the final live owners permits the original CPython graph collection and native finalizer to release the library.

## Explicit serialization scope

The original dtype type keeps `__module__ == 'torch'` and its canonical-name-string reducer. The main-thread context temporarily installs that exact live namespace in `sys.modules['torch']` for ordinary `pickle.dumps` and `pickle.loads`, then restores the previous state in a `finally` block. Nested scopes for the same namespace work. A different installed Torch module is refused and preserved. The implementation registers no custom reducer or persistent Torch alias.

The new regression covers all 57 names, 47 canonical identities and protocols 0 through 5: 342 value/protocol pairs and six heap-type/protocol pairs per cold. It checks identity, complete metadata journals, nested restoration, exception restoration and foreign-module refusal. Byte parity with a separate PyTorch pickle and unrestricted concurrent global-module replacement remain outside this bounded scope.

## Complete original regression

The old 27 workflow steps retain their original numerical, argument, reference-custody, native resource, ELF, process and ownership gates. The first checkout is fixed to the original commit; a separate checkout contains the new package. All original HIA and C-adapter files remain unchanged.

After the complete original producer and pure reader succeed, six additional original supervised processes run: arguments, objects and serialization for each of the two cold libraries. Each keeps the original 180-second qualification deadline and cleanup contract. Each cold executes all 30,186 argument recipes and 361,866 argument-kernel calls, all 329 property observations, 1,252 object requests, six partial-construction controls and four surviving-owner modes through the new package entry.

Only the original observers' bridge-loading dependency is routed. Their full observation code stays unchanged. The two receiving readers each have one exact process-command expectation replacement, with whole forward and inverse records; all semantic, refusal, traceback, raw-word, mapping and lifetime predicates remain intact. Every original argument and object journal is also compared byte for byte against its original cold run. A separate pure reader reconstructs the complete new comparisons and all supervisor/source/profile/binary custody without rerunning the application.

The original complete mode-preserving archive adds the whole new source, installed package and public outputs, including failure outputs. Transport success cannot promote a failed computation.

## Status and boundaries

Source review, actual CPython/native execution and actual serialization results are reported separately. The source package starts pending; the installer admits only the original bounded runtime. The new public regression needs its own actual complete receipt. No old job is relabelled as new execution.

This is an importable source-checkout package entry. Full Tensor/Python/C++ frontend qualification, wheel packaging and the unification of additional value objects remain separate work. The canonical runtime, public acceptance registry and coverage totals are unchanged. No Python dtype promotion table or replacement kernel is introduced.
