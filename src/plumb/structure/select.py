# 2026-12-11	ralcraft	Model, altloc and residue variant choice for gemmi structures

import gemmi

NOALT = "\0"
BOND = 2.0


def list_models(st):
    return [m.num for m in st]


def list_altlocs(st):
    letters = set()
    for m in st:
        for ch in m:
            for r in ch:
                for a in r:
                    if a.altloc != NOALT:
                        letters.add(a.altloc)
    return sorted(letters)


def choose_model(st, model=1):
    nums = list_models(st)
    if model in nums:
        return st[nums.index(model)]
    if model == 1:
        return st[0]
    raise ValueError(f"model {model} is not in this structure; models are {nums}")


def positions(chain):
    groups = []
    for r in chain:
        if groups and groups[-1][0].seqid.num == r.seqid.num and groups[-1][0].seqid.icode == r.seqid.icode:
            groups[-1].append(r)
        else:
            groups.append([r])
    return groups


def choose_position(variants, altloc="A"):
    letters = sorted({a.altloc for r in variants for a in r if a.altloc != NOALT})
    letter = altloc if altloc in letters else (letters[0] if letters else NOALT)
    chosen = 0
    for i, r in enumerate(variants):
        if letter != NOALT and any(a.altloc == letter for a in r):
            chosen = i
            break
    atoms = [a for a in variants[chosen] if a.altloc in (NOALT, letter)]
    names = {a.name for a in atoms}
    for i, r in enumerate(variants):
        if i != chosen:
            for a in r:
                if a.altloc == NOALT and a.name not in names:
                    atoms.append(a)
                    names.add(a.name)
    summary = []
    for lt in letters:
        aa = [r.name for r in variants if any(a.altloc == lt for a in r)][0]
        summary.append(f"{lt}:{aa}")
    return variants[chosen], atoms, "" if letter == NOALT else letter, ",".join(summary)


def sequence_numbers(chosen):
    seqs = [None] * len(chosen)
    by_subchain = {}
    for i, (r, atoms, letter, summary) in enumerate(chosen):
        if r.entity_type == gemmi.EntityType.Polymer:
            by_subchain.setdefault(r.subchain, []).append(i)
    for sub, idxs in by_subchain.items():
        if all(chosen[i][0].label_seq is not None for i in idxs):
            for i in idxs:
                seqs[i] = chosen[i][0].label_seq
        else:
            seq = 1
            for k, i in enumerate(idxs):
                if k > 0:
                    prev = chosen[idxs[k - 1]]
                    if bonded(prev[1], chosen[i][1]):
                        seq += 1
                    else:
                        seq += max(2, chosen[i][0].seqid.num - prev[0].seqid.num)
                seqs[i] = seq
    return seqs


def bonded(prev_atoms, atoms):
    for a1, a2 in [("C", "N"), ("O3'", "P")]:
        p = [a for a in prev_atoms if a.name == a1]
        q = [a for a in atoms if a.name == a2]
        if p and q:
            return p[0].pos.dist(q[0].pos) < BOND
    return False
