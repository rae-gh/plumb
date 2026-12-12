# 2026-12-12	ralcraft	DensityRspb moved from synthetic.py; defaults to PLUMB_DATA_DIR, lower-case code
# 2026-12-12	ralcraft	No PDB-format download; mmCIF only
# 2026-12-12	ralcraft	DensityEmdb for cryo-EM maps; method lookup from mmCIF
import os
import gzip
import shutil
import urllib.request
import gemmi
from plumb import PLUMB_DATA_DIR


class DensityRspb:
    def __init__(self, pdb_code, data_path=PLUMB_DATA_DIR):
        self.pdb_code = pdb_code.lower()
        mid = self.pdb_code[1:3]
        self.resolution = None
        self.path_data = os.path.expanduser(str(data_path))
        self.url_cif = f"https://files.rcsb.org/download/{self.pdb_code}.cif"
        self.url_raw_sf = f"https://files.rcsb.org/download/{self.pdb_code}-sf.cif"
        self.url_fofc2_sf = f"https://files.wwpdb.org/pub/pdb/validation_reports/{mid}/{self.pdb_code}/{self.pdb_code}_validation_2fo-fc_map_coef.cif.gz"
        self.url_fofc_sf = f"https://files.wwpdb.org/pub/pdb/validation_reports/{mid}/{self.pdb_code}/{self.pdb_code}_validation_fo-fc_map_coef.cif.gz"
        self.url_xml = f"https://files.wwpdb.org/pub/pdb/validation_reports/{mid}/{self.pdb_code}/{self.pdb_code}_validation.xml.gz"
        
        self.path_cif = f"{self.path_data}/{self.pdb_code}.rspb.cif"
        self.path_raw_sf = f"{self.path_data}/{self.pdb_code}-sf.rspb.cif"
        self.path_fofc2_sf = f"{self.path_data}/{self.pdb_code}_validation_2fo-fc_map_coef.rspb.cif.gz"
        self.path_fofc_sf = f"{self.path_data}/{self.pdb_code}_validation_fo-fc_map_coef.rspb.cif.gz"
        self.path_xml = f"{self.path_data}/{self.pdb_code}_validation.rspb.xml.gz"
        self.path_fofc2_ccp4 = f"{self.path_data}/{self.pdb_code}_2fofc.rspb.ccp4"
        self.path_fofc_ccp4 = f"{self.path_data}/{self.pdb_code}_fofc.rspb.ccp4"
        self.download()
        st = gemmi.read_structure(self.path_cif)
        self.resolution = st.resolution
        
    def download(self):
        if not os.path.exists(self.path_data):
            os.makedirs(self.path_data)
        if not os.path.exists(self.path_cif):
            urllib.request.urlretrieve(self.url_cif, self.path_cif)
        if not os.path.exists(self.path_raw_sf):
            urllib.request.urlretrieve(self.url_raw_sf, self.path_raw_sf)
        if not os.path.exists(self.path_fofc2_sf):
            urllib.request.urlretrieve(self.url_fofc2_sf, self.path_fofc2_sf)
        if not os.path.exists(self.path_fofc_sf):
            urllib.request.urlretrieve(self.url_fofc_sf, self.path_fofc_sf)
        if not os.path.exists(self.path_xml):
            urllib.request.urlretrieve(self.url_xml, self.path_xml)

        if not os.path.exists(self.path_fofc2_ccp4):
            doc_2fofc = gemmi.cif.read(self.path_fofc2_sf)
            rblock_2fofc = gemmi.as_refln_blocks(doc_2fofc)[0]
            grid_2fofc = rblock_2fofc.transform_f_phi_to_map('pdbx_FWT', 'pdbx_PHWT', sample_rate=3)
            ccp_2fofc = gemmi.Ccp4Map()
            ccp_2fofc.grid = grid_2fofc
            ccp_2fofc.update_ccp4_header()
            ccp_2fofc.write_ccp4_map(self.path_fofc2_ccp4)

        if not os.path.exists(self.path_fofc_ccp4):
            doc_fofc = gemmi.cif.read(self.path_fofc_sf)
            rblock_fofc = gemmi.as_refln_blocks(doc_fofc)[0]
            grid_fofc = rblock_fofc.transform_f_phi_to_map('pdbx_DELFWT', 'pdbx_DELPHWT', sample_rate=3)
            ccp_fofc = gemmi.Ccp4Map()
            ccp_fofc.grid = grid_fofc
            ccp_fofc.update_ccp4_header()
            ccp_fofc.write_ccp4_map(self.path_fofc_ccp4)

    def create_ccp4_from_sf(self, sf_path, ccp4_path):
        doc = gemmi.cif.read(sf_path)
        rblock = gemmi.as_refln_blocks(doc)[0]
        grid = rblock.transform_f_phi_to_map(
            'pdbx_FWT', 'pdbx_PHWT', sample_rate=3)
        ccp4 = gemmi.Ccp4Map()
        ccp4.grid = grid
        ccp4.update_ccp4_header()
        ccp4.write_ccp4_map(ccp4_path)


def model_path(pdb_code, data_path=PLUMB_DATA_DIR):
    pdb_code = pdb_code.lower()
    path_data = os.path.expanduser(str(data_path))
    path = f"{path_data}/{pdb_code}.rspb.cif"
    if not os.path.exists(path_data):
        os.makedirs(path_data)
    if not os.path.exists(path):
        urllib.request.urlretrieve(f"https://files.rcsb.org/download/{pdb_code}.cif", path)
    return path


def method(pdb_code, data_path=PLUMB_DATA_DIR):
    block = gemmi.cif.read(model_path(pdb_code, data_path)).sole_block()
    return " ".join(gemmi.cif.as_string(v) for v in block.find_values("_exptl.method")).upper()


def emdb_code(path_cif):
    block = gemmi.cif.read(path_cif).sole_block()
    for row in block.find("_database_2.", ["database_id", "database_code"]):
        if row.str(0).upper() == "EMDB":
            return row.str(1).upper()
    for row in block.find("_pdbx_database_related.", ["db_name", "db_id", "content_type"]):
        if row.str(0).upper() == "EMDB" and "associated" in row.str(2).lower():
            return row.str(1).upper()
    return None


class DensityEmdb:
    def __init__(self, pdb_code, data_path=PLUMB_DATA_DIR):
        self.pdb_code = pdb_code.lower()
        self.path_data = os.path.expanduser(str(data_path))
        self.path_cif = model_path(self.pdb_code, data_path)
        self.emdb_code = emdb_code(self.path_cif)
        if self.emdb_code is None:
            raise ValueError(f"{self.pdb_code} has no associated EMDB map")
        num = self.emdb_code.split("-")[1]
        self.url_map = f"https://ftp.ebi.ac.uk/pub/databases/emdb/structures/EMD-{num}/map/emd_{num}.map.gz"
        self.path_map_gz = f"{self.path_data}/emd_{num}.map.gz"
        self.path_map = f"{self.path_data}/emd_{num}.ccp4"
        self.download()
        self.resolution = gemmi.read_structure(self.path_cif).resolution

    def download(self):
        if not os.path.exists(self.path_map):
            if not os.path.exists(self.path_map_gz):
                urllib.request.urlretrieve(self.url_map, self.path_map_gz)
            with gzip.open(self.path_map_gz, "rb") as f_in:
                with open(self.path_map, "wb") as f_out:
                    shutil.copyfileobj(f_in, f_out)
