# ContractForge — Phase 1
Foundation only; not a completed hackathon submission.

Use Python 3.12 in Linux/WSL2. From this directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install pytest
 git clone https://github.com/pallets/click.git repositories/click
 git -C repositories/click checkout --detach 8.5.0
python -m pip install -e repositories/click
python main.py --repo repositories/click
```

Check evidence/baseline.log and evidence/repository.json. The origin check is a local safeguard, not cryptographic proof of upstream provenance. Verify the commit against the official remote before submission. Next install and verify Docker and `harbor==0.25.*` in a compatible environment. No Harbor packages are generated in this phase. Contract extraction, transformation, symbolic verification, feature synthesis, upstream novelty checks, packaging and validation remain to be implemented. No API keys are needed for this phase.

## Phase 2: finite-domain contract prototype
Install `click` and `pytest` in a virtual environment (or install the verified Click checkout in editable mode). Run `python contracts.py` and `python -m pytest -q test_contracts.py`. The prototype probes the imported Click version, transforms range rejection into an opt-in fallback policy, and emits a draft requirement and parameterized tests. It is a single hardcoded capability adapter, not yet an automatic discovery factory. No upstream novelty check, reference patch, Z3 verification or Harbor validation has been performed. The generated tests are exploratory and not an official task package. The baseline probe uses the installed Click package, not a verified Git commit.

## Phase 3: compliance-first discovery
Run `python main.py --repo /absolute/path/to/click --output evidence` after installing the exact checkout with `pip install -e /absolute/path/to/click`. Evidence must be outside the checkout. The pipeline checks origin, clean state, commit format, imported Click location and baseline pytest status before emitting capabilities.json. Origin checking alone is not cryptographic proof of upstream provenance: verify the commit against the official remote. Discovery ranks static public API candidates, not verified novel features. The earlier contracts.py demo is experimental only and must not be submitted as a generated task. Docker/Harbor validation, upstream novelty review and automated task synthesis remain pending.

## Phase 4: finite-domain symbolic core
`symbolic.py` compiles declarative equality predicates into exhaustive finite-domain test vectors, rejects missing/conflicting outcomes, and supports opt-in policy transformations preserving baseline outcomes when disabled. `python -m pytest -q` runs local unit tests. This is not Z3 integration or a completed task factory. The older range prototype is experimental only. No official tasks are validated. Next: connect verified repository evidence to contract proposals, then synthesize and validate Harbor packages. Do not submit this version as a completed pipeline.
