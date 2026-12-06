# ContractForge

Use Python 3.12. From the project root:

```bash
git clone https://github.com/pallets/click.git repositories/click
git -C repositories/click checkout --detach 8b19813f2bfca99f1018a587a8cf54fc959f2e5d
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-harness.txt -e repositories/click
python build_tasks.py
python local_trials.py
HARBOR_TELEMETRY=0 harbor lint --json generated/*
```

The generator checks the checkout, runs its baseline suite and records passing test IDs. It reads typed singleton declarations in Click's syntax tree, probes exported converters, then pairs compatible types with five authored sequence policies. Each output contains a feature brief, a Git patch, feature and regression manifests, Docker environments and a fractional verifier. This implementation supports one task family. Earlier manually specified examples remain under drafts/ for history.

Run the workflow “Grade generated Click tasks” in the private project repository for the Docker matrix. It checks each trial reward and saves Harbor logs. Local evidence is in local-trials.json. A search at upstream HEAD 08b803cf32ceb2ae6a772c62d5da42757a897d44 found no matching generated API names in source, tests or docs. The technical notes compare the nearest upstream built-in behaviors.

To exercise the package graders with fresh archives of the pinned source, run
`python verifier_trials.py`. The script records baseline, reference and mutation
rewards in `evidence/local-verifier-scores.json`. See
[the technical notes](HACKATHON_COMPLIANCE.md) for the task rules and validation scope.

[Open the standalone task explorer](demo/index.html) after downloading it. The [Harbor matrix](evidence/harbor-matrix.json) records the ten verified container rewards.

## Studio demo

[Watch the walkthrough on Google Drive](https://drive.google.com/file/d/1cPIRc14Ecx8jmWkdf9jxlCWmCNBRG-do/view). It shows package generation followed by the updated Studio running inputs across all five tasks. The browser playground simulates the rules. The results panel displays recorded Harbor Docker scores.
