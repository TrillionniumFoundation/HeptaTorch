# I64 public Tensor routes over the complete current client14

This package adds public transport routes for eight existing or newly implemented HIA integer operations. The numerical implementation, broadcast traversal, output layout, allocation, and lifetime remain in HIA. Python validates two owned untracked int64 Tensor operands and submits one command.

| Public function and Tensor method | Native command | Python operator |
| --- | --- | --- |
| bitwise_and | 158, version 1, action 1 | & and reflected method |
| bitwise_or | 158, version 1, action 2 | \| and reflected method |
| bitwise_xor | 158, version 1, action 3 | ^ and reflected method |
| bitwise_left_shift | 158, version 1, action 4 | << and reflected method |
| bitwise_right_shift | 158, version 1, action 5 | >> and reflected method |
| floor_divide | 150, version 1, action 4 | // and reflected method |
| remainder | 150, version 1, action 5 | % and reflected method |
| fmod | 150, version 1, action 6 | method and function |

Three full original files and their complete replacements are retained. Five literal insertions add one private Tensor transport helper, eight named methods, fourteen operator methods, one function-side operand validator, eight public functions, and their top-level exports. All existing bytes, including _binary, div, scalar arithmetic, real floating/complex paths, and NativeError, remain unchanged. The eleven other client files remain byte-identical.

The original client is the complete current hardsigmoid client14 recovered from the retained archive and matched against CONTRACT.current4211.json. This package does not substitute an older canonical client. Every source file is read completely and bound by bytes, Git blob identity, and SHA256; the changed files are replayed in both directions.

## Composition

Import the fixed apply_client.py and call:

    final14, complete_routes = derive_client14(repository, original14, custody)

original14 is the complete dictionary of fourteen original relative paths to bytes, already materialized by the parent recovery. The function independently reads the original recovery carriers, the current contract, all before/after carriers, the complete literal plan, and the fixed SOURCE control program. It returns the complete replacement client14 and its full manifest and inverse evidence. The parent must bind the program before importing it and retain its own full input custody.

The standalone SOURCE entry is:

    python3.12 -I -S -B continuation/i64_public_client_v1/apply_client.py \
      --repository REPOSITORY --input REPOSITORY/continuation/i64_public_client_v1/input.json \
      --input-sha256 INPUT_SHA256 --client ORIGINAL_CLIENT14 --output FRESH_OUTPUT

The standalone entry emits client14 and REPORT.json, and reads back all fourteen output files. The HIA source70 is unchanged by this client-only package. The joint source candidate separately needs the two complete shift function changes and the three complete signed-div/rem function changes.

## Actual checks required

source_controls.py compiles and imports all fourteen complete modules under an isolated package name. It verifies preservation of every existing complete top-level function and decorated method. It exercises the actual new Python routing bodies with a deliberately identified SOURCE-only metadata and transport fixture: 396 controls, including 70 positive routes, native-error propagation and continuation for all eight operations and statuses 1, 2, 3, and 7, dtype and gradient admission, released/foreign handles, scalar rejection, and unsupported out options. Seven targeted mutations are compiled and run through the same routing checks.

These SOURCE controls have not run on CPython in the authoring environment, which has no attached computer. The author did execute full-string forward and inverse transformations over all fourteen current files; an independent peer whole-read the three final files and control program and checked the mapping, preservation, and finite control population. Neither review transfers native or Torch qualification.

The separate actual public-client worker must import these exact final fourteen files, create real TensorSession inputs, invoke methods/functions/operators, compare native values and layout with the complete fixed Torch reference, preserve the complete transport, and require clean process exit. Until that actual execution succeeds, native public numerical qualification remains false.

## Explicit remaining domains

This package exposes equal int64 Tensor/Tensor operands in one session. It does not add scalar promotion, other dtype promotion, inplace/out variants, or rounding_mode options to the existing div API.

Native status 7 is shared by integral zero division and other existing admission failures. NativeError is retained unchanged, including its status and message. Exact PyTorch exception text is not qualified. The implementation does not infer ZeroDivisionError from every status 7 and performs no Python division or bitwise numerical fallback.
