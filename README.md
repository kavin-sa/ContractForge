# Draft package milestone

Run `python build_tasks.py` from this directory to regenerate five independent parameter-type tasks from authored specifications. Run `python local_trials.py` for baseline feature failures, passing reference features and upstream regression results. Each trial uses a fresh archive of the pinned source. Run `python package_validation.py drafts` for static Harbor checks. A Docker-enabled runner is required to verify the container images and artifact transfer. See `local-trials.json` for host results. Upstream novelty and participant-guide review are pending.

# ContractForge

ContractForge is a Track 1 Coding Task Factory prototype for the Innodata AI Hackathon. It analyzes a supplied software repository, records candidate behavioral capabilities, and is being extended toward reproducible feature-development tasks.

## Current status

The current codebase contains the Phase 4 finite-domain symbolic core and Phase 3 static discovery pipeline. The approved Pallets/Click source is checked out at tag `8.5.0` and commit `8b19813f2bfca99f1018a587a8cf54fc959f2e5d`. The upstream baseline test run passed in the recorded environment; see `evidence/baseline.log` and `evidence/baseline-summary.json`.

The static discovery output in `evidence/capabilities.json` is a list of candidates only. It does not prove novelty, task suitability, or correctness. The older `contracts.py` range transformation remains an experiment and is not one of the generated tasks.

No task packages have yet been certified. The participant-specific guide and task-interface specification were not present in the recovered project or the connected Drive/Library sources. Harbor `0.25.0` is installed in the local environment, but Docker is unavailable there, so Harbor container execution and oracle validation have not been performed. Do not report generated tasks or Harbor validation as complete until those gates have actually passed.

## Environment setup

Use Python 3.12. The approved repository is `https://github.com/pallets/click.git`, pinned to the `8.5.0` release commit above.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-harness.txt
git clone https://github.com/pallets/click.git repositories/click
git -C repositories/click checkout --detach 8.5.0
test "$(git -C repositories/click rev-parse HEAD)" = "8b19813f2bfca99f1018a587a8cf54fc959f2e5d"
python -m pip install -e repositories/click
```

The pinned harness dependencies are in `requirements-harness.txt`. Click is installed from the pinned approved checkout, not substituted with a package from another repository.

## Run the prototype

Run source inspection and baseline verification from the project root. Evidence is written outside the Click checkout:

```bash
python main.py --repo repositories/click --output evidence
```

Run ContractForge's local unit tests:

```bash
python -m pytest -q test_contracts.py test_discovery.py test_symbolic.py
```

Harbor task authoring and execution use the installed Harbor `0.25.x` CLI. The eventual packages must follow the participant-provided task interface as well as Harbor's task format; the participant interface still needs review before submission.

For a directory containing Harbor tasks, run the static package gate with:

```bash
python package_validation.py /path/to/tasks
```

It checks the Harbor version and runs `harbor lint --json`. Its success means only that Harbor's static checks passed; it does not run the reference solution, verifier, or model agent.

## Compliance and validation

Each task must identify its starting repository version and contain clear requirements, a working reference implementation, feature tests, and regression checks. Validation must show that the reference implementation passes, feature tests fail for missing or incorrect behavior, and the existing regression suite remains green. See `HACKATHON_COMPLIANCE.md` for the verified requirements and current evidence gaps.

Candidate generation is not the same as upstream novelty review. Candidate features must be checked against the pinned base and upstream Click history before they are proposed. Any manual review or correction must be documented. Results and limitations must be reported from actual runs only.
