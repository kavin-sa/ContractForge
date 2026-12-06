# ContractForge technical and validation notes

[Track 1 participant guide](https://docs.google.com/document/d/1dk_C057AJFQsL5UzmNZ1YoQB7AWSml7go0NUrX-UrCM/edit)

## Input and generation

The generator accepts a clean checkout of pallets/click at release 8.5.0, commit `8b19813f2bfca99f1018a587a8cf54fc959f2e5d`. It checks the origin and HEAD, runs upstream pytest, and records the IDs of passing tests. The recorded upstream result includes platform skips, deselected cases and one expected failure.

The factory parses annotated exports in Click's types module. A runtime probe checks the Python type each converter returns for a known input. A compatible converter supplies parsing semantics for each sequence rule. The rules, expected-output logic and test templates are authored. The resulting instructions, tests, manifests and implementation patches are generated deterministically. The package builder never applies patches to the source checkout.

| Feature | Behavior that distinguishes it |
| --- | --- |
| BoolConsensus | Converts aliases and rejects disagreement among Boolean values |
| IntIncreasing | Compiles signed, inclusive strided ranges into an ordered tuple, enforces a total expansion budget and supports Click option errors |
| FloatBounds | Enforces arity, finiteness and bound order, then computes the span |
| StringHistogram | Aggregates counts across the sequence while preserving first appearance |
| IntRuns | Counts consecutive equal converted integers and preserves separate runs |

All tasks exercise Click parameter types. The generator currently uses a finite policy catalogue. Searching the 3,330 commits reachable in the available upstream clone returned no source-history matches for the five API names under src/click. The built-in behavior comparison appears below.

## Grading and evidence

The verifier compares pytest outcomes with both manifests using node IDs. Any failed regression or missing required regression pass yields zero. With regressions intact, the reward is the fraction of required feature tests that pass. A missing feature ID yields zero. Baseline and reference evaluations run in separate clean archives in the local verifier harness. Its mutation checks exercise an incorrect return value and an intentionally failing regression check.

Run `python verifier_trials.py` to reproduce local scores. Docker validation uses the workflow in `.github/workflows/harbor.yml`. It invokes Harbor 0.25.0 once per task and agent, asserts the expected rewards, and retains job artifacts. All ten trials completed with the expected rewards. See [the matrix](evidence/harbor-matrix.json) and [the Docker logs](https://github.com/kavin-sa/ContractForge/actions/runs/47623042332). The first container build lacked less, causing 24 upstream pager regressions. The generator now installs less in both images. The passing run includes those tests.

## Tools and assumptions

OpenAI ChatGPT and Codex assisted with development, packaging and documentation. The factory and verifier run without model calls or API keys. Runtime components include Python, Git, pytest, Click, Harbor and Docker. The walkthrough records local generation and static validation. The Docker logs complement the recorded local walkthrough.

The source repository uses the BSD-3-Clause license. Each task records this license, repository URL and full starting commit. The generated tests use local inputs.

## Upstream behavior comparison

At upstream snapshot 08b803cf32ceb2ae6a772c62d5da42757a897d44, the built-in BoolParamType parses one token. BoolConsensus additionally checks agreement across tokens. IntRange and FloatRange constrain individual numeric values. IntIncreasing compiles a comma-delimited range grammar and checks ordering across emitted values and FloatBounds computes a span between two finite values. StringParamType converts an individual string. Tuple converts a fixed number of positional components and preserves their values. StringHistogram aggregates repeated tokens across the input, while IntRuns aggregates adjacent equal integers. This review covers the built-in parameter types at that snapshot. External plugins and subsequent upstream changes were outside the comparison.
