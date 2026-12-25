"""Enumerate matched design contrasts, not electromagnetic responses."""
from itertools import combinations, product
from pathlib import Path
from collections import Counter

paper = (Path(__file__).resolve().parents[1] / "paper.md").read_text(encoding="utf8")
table = paper.split(r"\label{tab:topdown}", 1)[1].split(r"\end{table}", 1)[0]
assert "neglect phase retardation in the transverse partial inductance" in paper
assert r"while sharing $\mathbf L_y$" in paper
assert r"Stages R4a--c perturb only $\mathbf L_y$ inside R0" in paper

# PDF pp. 4-5, 8. Keys: capacitance treatment, axial L, span, Ly support,
# retardation in retained Ly entries. Field values are categorical.
stages = {
    "R0":    ("3D",  "3D",    "lumped", "full",     0),
    "R1gap": ("cut", "3D",    "lumped", "full",     0),
    "R1":    ("2D",  "3D",    "lumped", "full",     0),
    "R2":    ("2D",  "local", "lumped", "full",     0),
    "R3":    ("2D",  "local", "MTL",    "full",     0),
    "R4a":   ("3D",  "3D",    "lumped", "bank",     0),
    "R4b":   ("3D",  "3D",    "lumped", "station",  0),
    "R4c":   ("3D",  "3D",    "lumped", "diagonal", 0),
}
rows = [s.split(",")[0].replace(r"$_{\mathrm{gap}}$", "gap")
        for s in table.splitlines() if s.startswith("R")]
assert rows == list(stages) and len(set(stages.values())) == len(rows)

def diff(a, b):
    return tuple(i for i, (x,y) in enumerate(zip(stages[a], stages[b])) if x != y)

assert [diff(a,b) for a,b in [("R0","R1"), ("R1","R2"), ("R2","R3")]] == [(0,), (1,), (2,)]
assert all(diff("R0", r) == (3,) for r in ("R4a", "R4b", "R4c"))
blocks = list(product(("S1", "S2"), (1,10,30,100,200,300)))
counts = Counter(diff(a,b) for _ in blocks for a,b in combinations(rows, 2))
print("blocks",len(blocks),"pairs per block",sum(counts.values())//len(blocks))
print("candidate pairs",sum(counts.values()),"delay only",counts[4,],"support only",counts[3,])
assert counts[4,] == 0 and counts[3,] > 0
# Positive control of the matching rule only. Never counted as a data row.
stages["test"] = stages["R0"][:-1] + (1,)
assert [r for r in rows if diff("test",r) == (4,)] == ["R0"]
