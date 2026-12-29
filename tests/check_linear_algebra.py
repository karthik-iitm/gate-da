"""Numerical reference calculations for the L1–L15 sets. Requires NumPy and SciPy."""
import json
from pathlib import Path

import numpy as np
from numpy.linalg import det, eigvalsh, inv, matrix_rank as rank, norm, solve
from scipy.linalg import block_diag, lu

I, D, J = np.eye, np.diag, np.ones
A = np.array([[1, 2], [3, 4]])
u = np.array([1, 2, 2])
a, b = D([2, 1, 4]), D([2, -1, 0])
H = I(6) - J((6, 6))/6
rot = np.array([[1, 0, 0], [0, .5, -np.sqrt(3)/2], [0, np.sqrt(3)/2, .5]])
skew_example = block_diag(I(4), [[0,-1],[1,0]], [[np.sqrt(3)/2,-.5],[.5,np.sqrt(3)/2]])
assert np.isclose(np.trace(skew_example @ skew_example), 3)
Q = np.array([[1, 1], [1, 3]])
c = np.array([2, 0])
T = 2*I(8) - I(8, k=1) - I(8, k=-1)
d = np.array([1, 2, -6, 24, 120])
energy = np.cumsum(np.square([8, 4, 3, 1]))
basis = np.vander(np.arange(5), increasing=True)
constraints = np.array([[1]*9, range(9), [(-1)**k for k in range(9)]])
diag = np.array([1, 1, 2, 2, 2, 3])
gram = np.array([[1, 1, 0], [0, 1, 1]])
plane = np.array([1, 2, 2])
v = np.array([1, 0, 0])
project = np.outer(plane, plane)/9
P = D([1]*7 + [0])
R = D([1]*3 + [0]*5)
oblique = np.array([[1, 4], [0, 0]])
cost = D([1, 2, 2])
minimum = solve(np.block([[cost, J((3, 1))], [J((1, 3)), np.zeros((1, 1))]]), [0, 0, 0, 6])[:3]
example = np.array([[1, 1, 1], [1, -1, 0]])
refs = [
    [rank(basis), solve([[1, 1], [1, -1]], [7, 1])[0], 5*6//2-1,
     9-rank(constraints), np.equal.outer(diag, diag).sum()],
    [rank([[1, 0], [0, 1], [1, 1]]), 2*3, det(gram@gram.T),
     rank(I(8)+np.roll(I(8), 1, axis=0)), rank((6*I(6)-J((6, 6)))/5)],
    [np.dot([2, -1, 3], [4, 5, 2]), np.trace(A@A),
     np.linalg.matrix_power([[1, 3], [0, 1]], 17)[0, 1],
     np.polynomial.polynomial.polydiv([0]*7+[1], [2, -3, 1])[1][1],
     10*np.trace(inv(I(3)+np.outer(u, u)))],
    [np.empty((9, 8))[4:, 3:].size, 7-3, rank(np.tile(I(4), (2, 2))),
     det(np.kron([[2, 1], [4, 5]], I(2))), 6-rank(np.block([[a, b], [b, a]]))],
    [norm(D([1, 1, 0])@[3, 4, 5])**2, np.mean([2, 4, 9]),
     norm(project@(3*v))**2, norm(P-R)**2, np.trace(H@D([1, 2, 3, 4, 5, 9])@H)],
    [norm([2, 3, 6]), det(D([-1, 1])), np.trace(I(9)-2*J((9, 9))/9),
     np.trace(rot@rot@rot), norm(skew_example-skew_example.T)**2],
    [np.linalg.matrix_power(D([1, 0]), 100)[0, 0]*7, rank(I(12)-D([1]*5+[0]*7)),
     next(k for k in range(-6, 7) if np.array_equal(np.linalg.matrix_power([[2, 1], [k, -1]], 2), [[2, 1], [k, -1]])),
     norm(oblique, 2)**2, det(2*I(7)-D([1]*4+[0]*3))],
    [np.array([2, -1])@[[2, 2], [2, 3]]@[2, -1], max(eigvalsh(D([3, 8]))),
     -c@solve(Q, c), minimum@cost@minimum,
     1/max(eigvalsh(np.outer([1, 1], [1, 1])))],
    [solve([[1, 1], [1, -1]], [8, 2])[0], 6/2*4,
     np.array([3, 1, 2])@np.linalg.pinv(example)@[2, 1],
     norm(np.linalg.pinv([plane])@[9])**2, solve(I(6)+J((6, 6)), np.arange(1, 7))[-1]],
    [15/3, 5-6/2*3, det(D([2, -3, 5])), np.tril_indices(8, -1)[0].size,
     sum(2*(6-i)**2 for i in range(1, 6))],
    [10/2, 12-2-7, 3-rank(I(3, k=1)), np.trace(np.linalg.matrix_power([[0, -3], [1, 5]], 3)),
     next(k for k in range(11) if sum([1]*k+[-1]*(10-k)) == -2)],
    [det([[4, 3], [2, 5]]), det(-2*D([1, 1, 4])),
     det(np.vander([1, 3, 6], increasing=True)), det(2*I(5)+J((5, 5))), det(T)],
    [9-4, 9-rank(J((7, 9))), rank(D([1]*5+[0]*3)@I(8)),
     rank(I(13, k=7)), rank(block_diag(*([I(3, k=1)]*4+[I(2, k=1)])))],
    [det(np.tril(J((7, 7)))), 10/4, solve([[1, 0, 0], [3, 1, 0], [-1, 4, 1]], [2, 7, 5])[2],
     sum(d[1:]/d[:-1]), 4*lu([[4, 1, 0], [2, 1, 1], [1, 3, 2]])[1][1, 0]],
    [norm(D([-7, 3, 2]), 2), norm(D([6, 8])), norm(np.outer([3, 4], [2, 1, 2]), 2),
     np.searchsorted(energy, .9*energy[-1])+1, norm(D([7, 5, 2])-D([4, 0, 0]))**2],
]
bank = Path(__file__).resolve().parents[1] / 'src' / 'originals'
prompts = set()
for n, expected in enumerate(refs, 1):
    questions = json.loads((bank / f'L{n}.json').read_text())
    prompts.update(q['prompt'] for q in questions)
    for level, value in enumerate(expected, 1):
        rows = [q for q in questions if q['level'] == level]
        assert sorted(0 if not q['options'] else min(2, len(q['answer'])) for q in rows) == [0, 1, 2]
        nat, = [q for q in rows if not q['options']]
        assert np.isclose(float(nat['answer']), value), (nat['id'], value)
assert len(prompts) == 225
print('225 distinct prompts, 75 format groups and 75 numerical keys passed')

# Regression keys for the reviewed option order. A dash denotes a NAT
# independently calculated above. These guard against accidental reordering.
choice_keys = [
    "A - BC D - BC C BC - C - ABD - AC B",
    "- A BCD BC - B - BD A ABC - B A - AD",
    "ACD - B A AB - C BD - B - AB - B ABD",
    "AD - C ACD D - BC - B ABC C - B BC -",
    "- BCD C - A AD - ABC B BC D - C CD -",
    "C - ABD - CD A B - ABC CD B - C - BD",
    "- BD D ABD - C D AC - ABD A - - D AD",
    "- A BD AB C - BC - A AC D - - BCD C",
    "- A ABD - CD A - D AD A ABC - AC D -",
    "ABD - C AC - A B - BCD AC - B CD - D",
    "C - ABD - D AC BCD A - AC C - - BC A",
    "A BC - - A ABC - D ACD A AC - B - AD",
    "C - ABC A AB - ACD - B - BC A - C ABC",
    "- ABC D AB C - B ABD - D - BCD BC B -",
    "- ABC A - AB D B ABD - - AB A BCD - D",
]
for topic, keys in enumerate(choice_keys, 1):
    rows = json.loads((bank / f'L{topic}.json').read_text())
    for index, (row, key) in enumerate(zip(rows, keys.split(), strict=True), 1):
        assert row['id'] == f'L{topic}-{index:02}'
        assert (row['answer'] if row['options'] else '-') == key, row['id']

# Check both constructions for the dimension bound in L1-15.
U = I(7)[:4]
V = I(7)[[0, 1, 4, 5]]
for expected, W in enumerate([I(7)[[0, 2, 4, 6]], I(7)[[0, 1, 2, 6]].copy()], 1):
    if expected == 2:
        W[2] += I(7)[4]
    assert rank(np.vstack([U, V, W])) == 7
    assert all(rank(np.vstack(pair)) == 6 for pair in [(U, V), (U, W), (V, W)])
    assert 4 - rank(W[:, 2:]) == expected

# Concrete checks on the spectral and rank arguments used in the solutions.
for angle in [.1, .55, 1.1]:
    direction = np.array([np.cos(angle), np.sin(angle)])
    product = D([1, 0]) @ np.outer(direction, direction)
    for k in range(1, 6):
        assert np.isclose(norm(np.linalg.matrix_power(product, k), 2), np.cos(angle)**(2*k-1))
assert np.isclose(norm(inv(D([1, 4])**2 + 4*I(2)) @ D([1, 4]), 2), .2)
assert np.isclose(det(2*I(5) + 2*D([6,0,0,0,0])), 224)
assert np.isclose(np.trace(np.linalg.matrix_power([[0,-3],[1,5]], 3)), 80)
assert np.isclose(np.trace(inv(I(3)+np.outer(u,u))), 2.1)
print('150 reviewed option keys and construction checks passed')
