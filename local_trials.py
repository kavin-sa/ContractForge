"""Exercise each draft on its own archive of the pinned source."""
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from build_tasks import PIN, REPO
from factory import specs

def main():
    source = subprocess.check_output(['git','-C',REPO,'archive',PIN])
    report = {}
    for name, *_ in specs(REPO):
        task = Path('generated',name.lower()).resolve()
        with tempfile.TemporaryDirectory() as tmp:
            with tarfile.open(fileobj=io.BytesIO(source)) as archive:
                archive.extractall(tmp,filter='data')
            env = dict(os.environ, PYTHONPATH=str(Path(tmp,'src')), PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
            def check(target):
                trial = subprocess.run([sys.executable,'-m','pytest','-q',target],cwd=tmp,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                return {'code':trial.returncode,'summary':trial.stdout.strip().splitlines()[-1]}
            feature = str(task/'tests/test_feature.py')
            before = check(feature)
            script = (task/"solution/reference.patch").read_bytes()
            subprocess.run(["git","apply","-"],input=script,cwd=tmp,check=True)
            after = check(feature)
            regression = check('tests')
            report[name] = dict(baseline_feature=before,reference_feature=after,reference_regression=regression)
            print(name,report[name],flush=True)
    Path('local-trials.json').write_text(json.dumps(report,indent=2)+'\n')
    return int(any(row['baseline_feature']['code'] != 1 or row['reference_feature']['code'] or row['reference_regression']['code'] for row in report.values()))

if __name__ == '__main__': sys.exit(main())
