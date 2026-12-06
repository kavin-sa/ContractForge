from discovery import discover

def test_discovery(tmp_path):
    root=tmp_path/'src/click'; root.mkdir(parents=True)
    (root/'sample.py').write_text('class Public:\n    def convert(self, x):\n        if x < 0:\n            raise ValueError(x)\n        return x\n    def _private(self):\n        if True: pass\n')
    rows=discover(tmp_path)
    assert len(rows)==1
    assert rows[0]['symbol']=='Public.convert'
    assert rows[0]['conditions']==['x < 0']
    assert rows[0]['status']=='candidate_only'

def test_empty(tmp_path):
    assert discover(tmp_path)==[]
