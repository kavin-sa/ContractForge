# Track 1 requirements and evidence

## Requirements verified from the public event page

The Innodata AI Hackathon event page describes Track 1 as a reusable strategy for generating realistic feature-development tasks from a supplied working repository and task interface. Each task package must include clear, achievable requirements, a reference implementation, tests that check the feature while protecting existing functionality, the starting repository version, and the supplied task interface. The implementation and tests must fit the repository's language, framework, dependencies, and execution environment.

The published validation expectation is evidence that the reference implementation satisfies the requirement, feature tests detect missing or incorrect behavior, and regression checks protect existing behavior. The published evaluation criteria are implementation/repeatability (25%), validity/validation (25%), meaningful variation (20%), originality/engineering judgment (15%), and practical impact/communication (15%).

Source: <https://hack2skill.com/event/innodata>

## Source restriction

The only project repository used here is `pallets/click`, from `https://github.com/pallets/click.git`, pinned to release tag `8.5.0` and commit `8b19813f2bfca99f1018a587a8cf54fc959f2e5d`. The checkout is detached at that commit and must remain clean during baseline validation. Any task must record this exact starting commit unless the participant-provided instructions designate a different supplied version.

## Validation completed

- Click baseline command: `python -m pytest -q`, run inside the pinned Click checkout.
- Result: exit code 0; 1,991 passed, 24 skipped, 31,000 deselected, 1 xfailed.
- ContractForge source discovery completed and wrote `evidence/capabilities.json`. Its 166 entries are candidate observations only, not validated or novel features.
- Harbor `0.25.0` and pytest `9.2.0` are installed in the task environment.
- A temporary Harbor-generated format probe passed Harbor `0.25.0` static lint through `package_validation.py`. This probe was stored outside the project and is not a Click task or package-validity result.

## Open gates

- The registered-participant guide and task-interface specification are not present in this checkout or the connected Drive/Library search results. Public-page requirements are not a substitute for that specification.
- Docker is unavailable in the execution environment. No Harbor task image build, oracle run, or Harbor verifier run has been performed.
- `package_validation.py` performs static Harbor lint only and reports `runtime_validation: not_run`; it does not certify task solvability.
- No task packages are marked valid or complete. Before that claim is made, each package needs to pass Harbor's static checks and the required execution checks, including reference-solution, feature-test, and regression validation.
- Candidate novelty has not been confirmed. Check each proposed change against the pinned Click version and relevant upstream history before accepting it as a task.
- No model evaluation results have been generated.

## Reporting policy

Report only observed results. Keep baseline evidence separate from proposed-task validation. Record any manual task edits or review decisions in the task documentation. Do not convert a candidate count, successful package generation, or static lint result into a claim that a task is solvable, discriminative, novel, or regression-safe.
