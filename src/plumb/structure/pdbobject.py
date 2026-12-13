# 2026-12-11	ralcraft	PdbObject built from gemmi: models, altlocs, insertion codes, seq, elements
# 2026-12-12	ralcraft	rid criterion uses seq separation within polymer chain
# 2026-12-12	ralcraft	DSSP removed for now
# 2026-12-12	ralcraft	rid criterion limits read as decimals
# 2026-12-12	ralcraft	Criteria parsed once; one limits check for rid, dis, occ
# 2026-12-12	ralcraft	Imports use renamed packages (structure, geometry, space, density)
# 2026-12-13	ralcraft	All alternates kept with what they cover; atoms stays the A position

from plumb.space import vectorthree as v3
from plumb.structure import select as sel
import pandas as pd
import json
import math
from functools import lru_cache

def separation(a, b):
    if a is b:
        return 0
    if a.label_chain == b.label_chain and a.seq is not None and b.seq is not None:
        return abs(a.seq - b.seq)
    return math.inf


@lru_cache(maxsize=None)
def parse_criteria(criteria):
    parsed = []
    for crit in criteria.split(","):
        if crit.strip() == "":
            continue
        if "|" not in crit:
            raise ValueError(f"criterion '{crit}' should be written key|value, e.g. aa|GLY or dis|<3.5")
        key, value = crit.split("|", 1)
        key = key.strip().lower()
        value = value.strip()
        if key in ["aa", "~aa"]:
            parsed.append((key, "", value.upper()))
        else:
            parsed.append((key,) + parse_limits(value))
    return tuple(parsed)


def parse_limits(value):
    for op in ["><", "<>"]:
        if op in value:
            lo, hi = value.split(op)
            return op, (float(lo), float(hi))
    if value[:1] in ["<", ">", "="]:
        return value[0], (float(value[1:]),)
    return "=", (float(value),)


def in_limits(x, op, limits):
    if op == "><":
        return limits[0] <= x <= limits[1]
    if op == "<>":
        return x <= limits[0] or x >= limits[1]
    if op == "<":
        return x <= limits[0]
    if op == ">":
        return x >= limits[0]
    return x == limits[0]


amino_acids = ["ala","arg","asn","asp","cys","gln","glu","gly","his","ile","leu","lys","met","phe","pro","ser","thr","trp","tyr","val"]


class PdbObject(object):
    def __init__(self, pdb_code, pdb_path=""):
        self.pdb_code = pdb_code
        self.pdb_path = pdb_path
        self.resolution = None
        self.exp_method = ""
        self.model = None
        self.models = []
        self.altloc = ""
        self.altloc_letters = []
        self.chains = {}
        self.lines = []

    def __str__(self):
        return f"{self.pdb_code}\t{self.resolution}\t{self.exp_method}"

    def available_models(self):
        return self.models

    def available_altlocs(self):
        return self.altloc_letters

    def add_atoms(self, st, model=1, altloc="A"):
        self.resolution = st.resolution if st.resolution > 0 else None
        self.exp_method = st.info["_exptl.method"].lower() if "_exptl.method" in st.info else ""
        self.models = sel.list_models(st)
        self.altloc_letters = sel.list_altlocs(st)
        self.altloc = altloc
        m = sel.choose_model(st, model)
        self.model = m.num
        everything = frozenset(self.altloc_letters) if self.altloc_letters else frozenset([""])
        atom_no = 0
        ridx = 0
        for ch in m:
            groups = sel.positions(ch)
            chosen = [sel.choose_position(v, altloc) for v in groups]
            seqs = sel.sequence_numbers(chosen)
            resdic = self.chains.setdefault(ch.name, {})
            for variants, (r, atoms, letter, summary), seq in zip(groups, chosen, seqs):
                icode = r.seqid.icode.strip()
                resd = PdbResidue(r.name, r.seqid.num, ridx, icode, seq, r.subchain, summary)
                made = {}
                # every alternate is kept in all_atoms; atoms is the one position at altloc (A by default)
                for gr, a, covers in sel.covered_atoms(variants, everything):
                    atom_no += 1
                    alt = "" if a.altloc == sel.NOALT else a.altloc
                    element = a.element.name.upper()
                    one_atom = PdbAtom(ch.name, resd, element, a.name, atom_no, "Y" if alt else "N", a.occ, a.b_iso, a.pos.x, a.pos.y, a.pos.z, alt, covers, gr.name)
                    made.setdefault((a.name, alt), one_atom)
                    made[(gr.name, a.name, alt)] = one_atom
                    resd.all_atoms.append(one_atom)
                for a in atoms:
                    alt = "" if a.altloc == sel.NOALT else a.altloc
                    one_atom = made.get((r.name, a.name, alt), made[(a.name, alt)])
                    self.add_line_string(one_atom.atom_no, r.seqid.num, r.name, a.name, ch.name, alt, a.pos.x, a.pos.y, a.pos.z, a.occ, a.b_iso, one_atom.atom_type)
                    resd.atoms[a.name] = one_atom
                resdic[resd.label] = resd
                ridx += 1

    def elementInList(self,element, atomlist):
        for atm in atomlist:
            if element in atm:
                return True, atm
        return False, None

    ######## MAP interface #####################
    def get_first_three(self):
        atm1, atm2, atm3 = {},{},{}
        count = 0
        for atm in self.lines:
            if atm["atm"] == "CA" and (atm["version"] == "A" or atm["version"] == ""):
                atm1 = atm
                count += 1
            elif atm["atm"] == "C" and (atm["version"] == "A" or atm["version"] == ""):
                atm2 = atm
                count += 1
            elif atm["atm"] == "O" and (atm["version"] == "A" or atm["version"] == ""):
                atm3 = atm
                count += 1
            if count == 3:
                return atm1,atm2,atm3
        return atm1,atm2,atm3

    def get_coords_key(self,key):
        atm = self.get_atm_key(key)
        if atm == {} or atm == None:
            return "(0,0,0)"
        return f"({atm['x']},{atm['y']},{atm['z']})"

    def get_coords(self,atm):
        if atm == {}:
            return "(0,0,0)"
        return f"({atm['x']},{atm['y']},{atm['z']})"

    def get_atm_key(self,key):
        #A:709@C.A
        try:
            sx = key.split("@")
            s01 = sx[0].split(":")
            s23 = sx[1].split(".")
            ch,rid,am,ver = s01[0],s01[1],s23[0],s23[1]
            for atm in self.lines:
                if atm["chain"] == ch:
                    if int(atm["rid"]) == int(rid):
                        if atm["atm"] == am:
                            if atm["version"] == ver:
                                return atm
        except Exception as e:
            print("Error finding key",key,e)
            return {}
        return {}

    def get_key(self,atm):
        if atm == {}:
            return ""
        #A:709@C.A
        return f"{atm['chain']}:{atm['rid']}@{atm['atm']}.{atm['version']}"

    def get_description(self,atm,dis):
        if atm == {}:
            return ""
        #A:709@C.A
        return f"{round(dis,3)}:{atm['aa']}:{atm['chain']}:{atm['rid']}@{atm['atm']}.{atm['version']}"

    def get_next_key(self,key, offset=1):
        try:
            if len(key) < 4:
                return ""
            atm = self.get_atm_key(key)
            ridn = int(atm["rid"]) + offset
            atm_key = f"{atm['chain']}:{ridn}@{atm['atm']}.{atm['version']}"
            next_atm = self.get_atm_key(atm_key)
            if next_atm == {}:
                return "", {}
            else:
                return f"{atm['chain']}:{ridn}@{atm['atm']}.{atm['version']}", next_atm
        except Exception as e:
            print("Error finding next key",key,e)
            return "", {}

    def get_atom_coords(self):
        atoms = []
        for atm in self.lines:
            coord = v3.VectorThree(atm["x"],atm["y"],atm["z"])
            atoms.append(coord)
        return atoms

    def get_inscope_atoms(self,anchor,distance,log_level=0):
        in_scope = []
        for atm in self.lines:
            crd = v3.VectorThree(float(atm["x"]),float(atm["y"]),float(atm["z"]))
            dis = anchor.distance(crd)
            if dis <= distance:
                in_scope.append(atm)
                if log_level > 0:
                    print("neighbour in scope", self.get_description(atm,dis))
        return in_scope

    def get_neighbours(self,coord,rnge,atoms=None,ishtml=False):
        a = ""
        if atoms == None:
            atoms = self.lines
        for atm in atoms:
            crd = v3.VectorThree(float(atm["x"]),float(atm["y"]),float(atm["z"]))
            dis = coord.distance(crd)
            if dis >= rnge[0] and dis <= rnge[1]:
                desc = self.get_description(atm,dis)
                if desc not in a:
                    if ishtml:
                        a+="<br>......"+ desc
                    else:
                        a+="\n......"+desc
        return a
    ##################################################################################

    def dataFrame(self):
        dicdfs = []
        for chain,resdic in self.chains.items():
            for no,res in resdic.items():
                for atm in res.all_atoms:
                    dic={'pdbCode':self.pdb_code,'resolution':self.resolution,
                    'chain':atm.chain,'aa':atm.aa,'rid':res.rid,'ridx':res.ridx,
                    'atom':atm.atom_name, 'atomNo':atm.atom_no,'element':atm.atom_type,
                    'bfactor':atm.bfactor, 'occupancy':atm.occupancy,
                    'x':atm.x, 'y':atm.y, 'z':atm.z,
                    'icode':res.icode, 'seq':res.seq, 'label_chain':res.label_chain,
                    'altloc':atm.altloc, 'altlocs':res.altlocs, 'covers':covers_text(atm.covers)}
                    dicdfs.append(dic)
        return pd.DataFrame(dicdfs)

    # if we add lines from a cif file I will do something different
    def add_line_string(self,aid, rid, aa, am, ch, ver, x, y, z, occ, bf, ele):
        #ATOM    435  OE1AGLU A  23      12.418  13.330   0.541  0.58  7.57           O
        #if "ATOM" in line[:6] or "HETATM" in line[:8]:
            #aid = line[6:12].strip()
            #am = line[12:16].strip()
            #ver = line[16:17].strip()
            #aa = line[17:21].strip()
            #ch = line[21:23].strip()
            #rid = line[23:29].strip()
            #x = line[29:38].strip()
            #y = line[38:46].strip()
            #z = line[46:54].strip()
            #occ = line[54:60].strip()
            #bf = line[60:66].strip()
            #ele = line[66:].strip()
        atm = {}
        atm["rid"] = rid
        atm["aid"] = aid
        atm["aa"] = aa
        atm["atm"] = am
        atm["chain"] = ch
        if ver == "":
            ver = "A"
        atm["version"] = ver
        atm["x"] = x
        atm["y"] = y
        atm["z"] = z
        atm["occupancy"] = occ
        atm["bfactor"] = bf
        atm["element"] = ele
        self.lines.append(atm)
        #if "HETATM" in line[:8]:
        #    print(line)
        #    print(atm)

    #################################
    def toJson(self):
        return json.dumps(self, default=lambda o: o.__dict__)

    def fromJson(self, jsndic):
        self.pdb_code = jsndic["pdb_code"]
        self.lines = jsndic["lines"]



def covers_text(covers):
    return "".join(sorted(covers))


class PdbResidue:
    def __init__(self, amino_acid, rid, ridx, icode="", seq=None, label_chain="", altlocs=""):
        self.atoms = {}
        self.all_atoms = []
        self.elements = {}
        self.amino_acid = amino_acid
        self.rid = rid
        self.ridx = ridx
        self.icode = icode
        self.seq = seq
        self.label_chain = label_chain
        self.altlocs = altlocs
        self.label = f"{rid}{icode}"

    def __str__(self):
       delim = "\t"
       return f"{self.amino_acid}{delim}{self.label}{delim}{self.ridx}"

    def infoResd(self):
       delim = "|"
       return f"{self.amino_acid}{delim}{self.label}"


class PdbAtom:
    def __init__(self, chain,res,atom_type,atom_name,atom_no,disordered,occupancy,bfactor,x,y,z,altloc="",covers=frozenset([""]),aa=None):
        self.info = {}
        self.chain = chain
        self.res = res
        self.atom_type = atom_type
        self.atom_name = atom_name
        self.atom_no = atom_no
        self.disordered = disordered
        self.occupancy = occupancy
        self.bfactor = bfactor
        self.x = x
        self.y = y
        self.z = z
        self.altloc = altloc
        self.covers = covers
        self.aa = aa if aa is not None else res.amino_acid

    def __str__(self):
        delim = "\t"
        return f"{self.atom_type}{delim}{self.atom_name}{delim}{self.atom_no}{delim}{self.disordered}{delim}{self.occupancy}{delim}{self.bfactor}{delim}({self.x}{self.y}{self.z})"

    def infoAtom(self):
        delim = "|"
        return f"({self.chain}{delim}{self.aa}{delim}{self.res.label}{delim}{self.atom_name}{delim}{self.atom_no})"

    def matchesCriteria(self, criteria, residues=[], dis=-1):
        for key, op, value in parse_criteria(criteria):
            aa = self.aa.upper()
            if key == "aa":
                if not (aa == value or (value == "20" and aa.lower() in amino_acids)):
                    return False
            elif key == "~aa":
                if aa == value:
                    return False
            elif key == "rid":
                if not all(in_limits(separation(other, self.res), op, value) for other in residues):
                    return False
            elif key == "dis" and dis != -1:
                if not in_limits(float(dis), op, value):
                    return False
            elif key == "occ":
                if not in_limits(float(self.occupancy), op, value):
                    return False
        return True
