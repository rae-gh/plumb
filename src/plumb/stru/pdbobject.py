# 2026-12-11	ralcraft	PdbObject built from gemmi: models, altlocs, insertion codes, seq, elements

from plumb.vxyz import vectorthree as v3
from plumb.stru import select as sel
import pandas as pd
import json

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
        atom_no = 0
        ridx = 0
        for ch in m:
            chosen = [sel.choose_position(v, altloc) for v in sel.positions(ch)]
            seqs = sel.sequence_numbers(chosen)
            resdic = self.chains.setdefault(ch.name, {})
            for (r, atoms, letter, summary), seq in zip(chosen, seqs):
                icode = r.seqid.icode.strip()
                resd = PdbResidue(r.name, r.seqid.num, ridx, icode, seq, r.subchain, summary)
                for a in atoms:
                    atom_no += 1
                    alt = "" if a.altloc == sel.NOALT else a.altloc
                    element = a.element.name.upper()
                    one_atom = PdbAtom(ch.name, resd, element, a.name, atom_no, "Y" if alt else "N", a.occ, a.b_iso, a.pos.x, a.pos.y, a.pos.z, alt)
                    self.add_line_string(atom_no, r.seqid.num, r.name, a.name, ch.name, alt, a.pos.x, a.pos.y, a.pos.z, a.occ, a.b_iso, element)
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
                for attype,atm in res.atoms.items():
                    dic={'pdbCode':self.pdb_code,'resolution':self.resolution,
                    'chain':atm.chain,'aa':res.amino_acid,'rid':res.rid,'ridx':res.ridx,
                    'atom':atm.atom_name, 'atomNo':atm.atom_no,'element':atm.atom_type,
                    'bfactor':atm.bfactor, 'occupancy':atm.occupancy,
                    'x':atm.x, 'y':atm.y, 'z':atm.z,
                    'icode':res.icode, 'seq':res.seq, 'label_chain':res.label_chain,
                    'altloc':atm.altloc, 'altlocs':res.altlocs}
                    dicdfs.append(dic)
        return pd.DataFrame(dicdfs)

    def dsspDataFrame(self):
        from Bio.PDB import PDBParser
        from Bio.PDB.DSSP import DSSP
        import warnings as _warnings

        try:
            parser = PDBParser(QUIET=True)
            structure = parser.get_structure('protein', self.pdb_path)
            model = structure[0]
            with _warnings.catch_warnings():
                _warnings.simplefilter("ignore")
                dssp = DSSP(model, self.pdb_path, dssp='mkdssp')
            # Build dataframe matching your existing format
            # seq is list of (chain, resnum, resname) tuples
            dicdssp = []
            chn=""
            res=""
            for chain in dssp.keys():
                chn = chain[0]
                res = chain[1][1]
                dsp = dssp[chain][2]
                dic = {'pdbCode':self.pdb_code,'chain':chn,'rid':res,'dssp':dsp}
                dicdssp.append(dic)

            return pd.DataFrame.from_dict(dicdssp)

        except Exception as e:
            print(f"DSSP failed for {self.pdb_code}: {e}")
            return pd.DataFrame()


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



class PdbResidue:
    def __init__(self, amino_acid, rid, ridx, icode="", seq=None, label_chain="", altlocs=""):
        self.atoms = {}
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
    def __init__(self, chain,res,atom_type,atom_name,atom_no,disordered,occupancy,bfactor,x,y,z,altloc=""):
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

    def __str__(self):
        delim = "\t"
        return f"{self.atom_type}{delim}{self.atom_name}{delim}{self.atom_no}{delim}{self.disordered}{delim}{self.occupancy}{delim}{self.bfactor}{delim}({self.x}{self.y}{self.z})"

    def infoAtom(self):
        delim = "|"
        return f"({self.chain}{delim}{self.res.infoResd()}{delim}{self.atom_name}{delim}{self.atom_no})"

    def matchesCriteria(self, criteria,rids=[],dis=-1):
        if criteria == "":
            return True
        crits = criteria.split(",")
        for crit in crits:
            cri = crit.split("|")
            if cri[0].lower() == "aa":
                if self.res.amino_acid.upper() == cri[1].upper() or (cri[1].upper()=="20" and self.res.amino_acid.lower() in amino_acids) :
                    pass
                else:
                    return False
            if cri[0].lower() == "~aa":
                if self.res.amino_acid.upper() == cri[1].upper():
                    return False
                else:
                    pass

            elif cri[0].lower() == "rid" and len(rids) > 0:
                if "><" in cri[1]: # this is between the values
                    crits = cri[1].split('>')
                    crit_dis1 = float(crits[0])
                    crit_dis2 = float(crits[1][1:])
                    for rid in rids:
                        if abs(int(rid)-int(self.res.rid)) >= int(crit_dis1) and abs(int(rid)-int(self.res.rid)) <= int(crit_dis2):
                            pass
                        else:
                            return False
                elif "<>" in cri[1]: # these are at the extremes
                    crits = cri[1].split('<')
                    crit_dis1 = float(crits[0])
                    crit_dis2 = float(crits[1][1:])
                    for rid in rids:
                        if abs(int(rid)-int(self.res.rid)) <= int(crit_dis1) or abs(int(rid)-int(self.res.rid)) >= int(crit_dis2):
                            pass
                        else:
                            return False
                elif ">" in cri[1]:
                    crit_dis = cri[1][1:]
                    for rid in rids:
                        if abs(int(rid)-int(self.res.rid)) >= int(crit_dis):
                            pass
                        else:
                            return False
                elif "<" in cri[1]:
                    crit_dis = cri[1][1:]
                    for rid in rids:
                        if abs(int(rid)-int(self.res.rid)) <= int(crit_dis):
                            pass
                        else:
                            return False

            elif cri[0].lower() == "dis" and dis != -1:
                if "><" in cri[1]: #betweem
                    crits = cri[1].split('>')
                    crit_dis1 = float(crits[0])
                    crit_dis2 = float(crits[1][1:])
                    if dis >= crit_dis1 and dis <= crit_dis2:
                        pass
                    else:
                        return False
                elif "<>" in cri[1]: #extremes
                    crits = cri[1].split('<')
                    crit_dis1 = float(crits[0])
                    crit_dis2 = float(crits[1][1:])
                    if dis <= crit_dis1 or dis >= crit_dis2:
                        pass
                    else:
                        return False
                elif "<" in cri[1]:
                    crit_dis = cri[1][1:]
                    if float(dis) <= float(crit_dis):
                        pass
                    else:
                        return False
                elif ">" in cri[1]:
                    crit_dis = cri[1][1:]
                    if float(dis) >= float(crit_dis):
                        pass
                    else:
                        return False

            elif cri[0].lower() == "occ":
                if "=" in cri[1]:
                    crit_occ = cri[1][1:]
                    if float(self.occupancy) == float(crit_occ):
                        pass
                    else:
                        return False
                elif "<" in cri[1]:
                    crit_occ = cri[1][1:]
                    if float(self.occupancy) <= float(crit_occ):
                        pass
                    else:
                        return False
                elif ">" in cri[1]:
                    crit_occ = cri[1][1:]
                    if float(self.occupancy) >= float(crit_occ):
                        pass
                    else:
                        return False

        return True

