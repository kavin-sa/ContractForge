"""Compose discovered Click converters with typed sequence policies."""
import ast
from collections import Counter
from pathlib import Path
import click
from range_policy import increasing_policy

# Each policy describes an operation over converted values.
POLICIES = [
    (bool, "Consensus", "return the common value and reject disagreement",
     "if len(set(values)) == 1: return values[0]", ("yes,1","off,no","on,off")),
    (int, "Increasing", "return a tuple if values increase strictly and reject other sequences",
     "if all(a < b for a,b in zip(values,values[1:])): return tuple(values)", ("1,2,4","3,3","2,1")),
    (float, "Bounds", "require exactly two finite values in ascending or equal order and return their difference",
     "if len(values)==2 and all(math.isfinite(x) for x in values) and values[0]<=values[1]: return values[1]-values[0]", ("1.5,4","2,2","2,1","1","nan,2")),
    (str, "Histogram", "return a dictionary counting occurrences, preserving first appearance order",
     "return dict(Counter(values))", ("b,a,b","a","a,A")),
    (int, "Runs", "return consecutive equal-value runs as a tuple of (value,count) pairs",
     "return tuple((key,sum(1 for _ in group)) for key,group in groupby(values))", ("1,01,2,1","3","2,2")),
]

def specs(repo):
    source = repo/'src/click/types.py'
    if Path(click.__file__).resolve().parent != source.resolve().parent:
        raise RuntimeError("Install the pinned checkout in editable mode")
    exports = sorted(n.target.id for n in ast.parse(source.read_text()).body
                     if isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name)
                     and n.target.id.isupper())
    for typ,suffix,brief,operation,examples in POLICIES:
        for symbol in exports:
            converter = getattr(click,symbol,None)
            if not isinstance(converter, click.ParamType) or symbol=='UNPROCESSED': continue
            try: probe = converter.convert('1',None,None)
            except click.BadParameter: continue
            if type(probe) is typ: break
        else: raise ValueError(f"No source converter supports {typ}")
        name = symbol.title()+suffix
        if suffix == "Increasing":
            yield increasing_policy(name, symbol)
            continue
        body = ("from itertools import groupby\nfrom collections import Counter\nimport math\n"
                "fields = value.split(',')\nif all(fields):\n"
                f"    values = [{symbol}.convert(field,param,ctx) for field in fields]\n"
                +"\n".join("    "+line for line in operation.splitlines()))
        good,bad={},["","1,,2"]
        for raw in examples:
            vals=[converter.convert(v,None,None) for v in raw.split(',')]
            if suffix=="Consensus":
                if len(set(vals))>1: bad.append(raw); continue
                expected=vals[0]
            elif suffix=="Increasing":
                if sorted(set(vals))!=vals: bad.append(raw); continue
                expected=tuple(vals)
            elif suffix=="Bounds":
                import math
                if len(vals)!=2 or not all(map(math.isfinite,vals)) or vals[1]<vals[0]: bad.append(raw); continue
                expected=vals[1]-vals[0]
            elif suffix=="Histogram": expected=dict(Counter(vals))
            else:
                runs=[]
                for v in vals:
                    if runs and runs[-1][0]==v: runs[-1]=(v,runs[-1][1]+1)
                    else: runs.append((v,1))
                expected=tuple(runs)
            good[raw]=expected
        yield name, f"Split a string on commas, reject empty fields, convert each field with click.{symbol}, then {brief}.", body, good, bad
