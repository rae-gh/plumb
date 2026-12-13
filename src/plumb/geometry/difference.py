# 2026-12-12	ralcraft	Differences in geometry for every pair of structures
# 2026-12-12	ralcraft	Chains paired by matching residues, as for superposition; chain_2 column
# 2026-12-13	ralcraft	Alternates compared each with each; covers_1 and covers_2 columns
import itertools
import pandas as pd
from plumb.geometry.maker import parse_measure, expand_shorthand, is_multi
from plumb.structure.align import chain_pairs

KEY = ["chain", "rid", "icode", "aa"]


def differences(df_geos):
    measures = [c for c in df_geos.columns if f"info_{c}" in df_geos.columns]
    parsed = {m: parse_measure(expand_shorthand(m)) for m in measures}
    measures = [m for m in measures if not is_multi(parsed[m][1])]
    dihedrals = [m for m in measures if parsed[m][0] == "normal" and len(parsed[m][1]) == 4]
    alt = ["covers"] if "covers" in df_geos.columns else []
    cols = ["pdb_code_1", "pdb_code_2", "chain", "chain_2", "rid", "icode", "aa"] + [f"{c}_{i}" for c in alt for i in (1, 2)]
    for m in measures:
        cols += [f"{m}_1", f"{m}_2", f"d_{m}"]
    frames = []
    codes = list(dict.fromkeys(df_geos["pdb_code"]))
    for code1, code2 in itertools.combinations(codes, 2):
        # every alternate location of one structure is compared with every alternate of the other
        one = df_geos[df_geos["pdb_code"] == code1][KEY + alt + measures].drop_duplicates(subset=KEY + alt)
        two = df_geos[df_geos["pdb_code"] == code2][KEY + alt + measures].drop_duplicates(subset=KEY + alt)
        pairs = chain_pairs(one, two)
        two = two.assign(chain_2=two["chain"], chain=two["chain"].map(pairs)).dropna(subset=["chain"])
        both = one.merge(two, on=KEY, suffixes=("_1", "_2"))
        if len(both) == 0:
            continue
        both.insert(0, "pdb_code_2", code2)
        both.insert(0, "pdb_code_1", code1)
        for m in measures:
            d = both[f"{m}_2"] - both[f"{m}_1"]
            if m in dihedrals:
                d = (d + 180) % 360 - 180
            both[f"d_{m}"] = d
        frames.append(both[cols])
    if len(frames) == 0:
        return pd.DataFrame(columns=cols)
    return pd.concat(frames, ignore_index=True)
