"""Synthetic validation cases. These do not prove semantic recognition of a video."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
import check_storytime as gate

class Gates(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'contract.json'
        gate.init_contract(self.path)
        self.data = gate.read(self.path)
        self.data['read_complete'] = True
        for c in self.data['characters'].values(): c['visually_reviewed'] = True
        logo = gate.ROOT / 'assets/references/oruga-logo-crop.png'
        self.data['assets'] = [{'id':'logo','owner':'oruga','path':str(logo),'sha256':gate.sha(logo)}]
        self.data['branding']['logo_asset_id'] = 'logo'
        self.data['preflight_checks'] = dict.fromkeys(gate.PREFLIGHT, 'PASS')
        self.data['scenes'] = [{'id':'s1','speaker':'juka','visible':['juka'],'line':'Soy Juka, el dot del Oruga.','events':[]}]
    def tearDown(self): self.temp.cleanup()
    def errors(self):
        self.path.write_text(json.dumps(self.data), encoding='utf-8')
        return gate.preflight(self.path)[1]
    def test_consistent_declared_fixture(self): self.assertEqual(self.errors(), [])
    def test_swapped_roles_fail(self):
        self.data['characters']['juka']['role']='user'; self.assertTrue(self.errors())
    def test_wrong_avatar_fails(self):
        self.data['characters']['juka']['avatar']='caterpillar-guayabera'; self.assertTrue(self.errors())
    def test_oruga_saying_juka_fails(self):
        self.data['scenes'][0]['speaker']='oruga';self.data['scenes'][0]['visible']=['oruga']; self.assertTrue(self.errors())
    def test_bong_owned_by_juka_fails(self):
        self.data['scenes'][0]['events']=[{'type':'bong','owner':'juka','start':0,'end':2}]; self.assertTrue(self.errors())
    def test_unknown_review_fails(self):
        self.data['preflight_checks']['visual_reference_match']='UNKNOWN'; self.assertTrue(self.errors())
    def test_stale_skill_fails(self):
        self.data['skill_sha256']='0'*64; self.assertTrue(self.errors())
    def test_unread_skill_fails(self):
        self.data['read_complete']=False; self.assertTrue(self.errors())
    def test_wrong_reference_fails(self):
        self.data['characters']['juka']['reference']=copy.deepcopy(self.data['characters']['oruga']['reference']); self.assertTrue(self.errors())
    def test_corrupt_asset_hash_fails(self):
        self.data['assets'][0]['sha256']='0'*64; self.assertTrue(self.errors())
    def test_brand_change_without_request_fails(self):
        self.data['branding']['outro']='Soy Oruga, el dot'; self.assertTrue(self.errors())
    def test_delivery_missing_review_evidence_fails(self):
        self.assertEqual(self.errors(), [])
        report = self.path.parent/'review.json'; report.write_text('{}')
        errors=[];gate.delivery(self.path,report,self.data,errors);self.assertTrue(errors)
    def test_all_manifest_hashes_match(self):
        for f in gate.read(gate.ROOT/'assets/manifest.json')['files']:
            self.assertEqual(gate.sha(gate.ROOT/'assets'/f['path']),f['sha256'])

if __name__=='__main__': unittest.main()
