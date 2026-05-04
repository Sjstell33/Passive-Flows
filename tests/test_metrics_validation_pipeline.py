import unittest, subprocess
from pathlib import Path
from passiveflows.h1_h2.pipeline import run
from passiveflows.io import read_csv_records, read_json
from passiveflows.hashing import sha256_file
from passiveflows.handoff.package import main as handoff_main

class TestSprint2D(unittest.TestCase):
    def fixture(self): return 'data/raw_public/fixtures/ici_active_index_monthly_fixture.csv'
    def test_manual_file_absent_default(self): self.assertFalse(Path('data/raw_public/manual/ici_active_index_monthly.csv').exists())
    def test_real_public_no_fallback(self): self.assertRaises(SystemExit, run,'config/project_config.json',False,'real_public','data/raw_public/manual/ici_active_index_monthly.csv')
    def test_real_public_missing_fails_clearly(self):
        p=subprocess.run(['make','h1h2-real-public'],capture_output=True,text=True)
        self.assertNotEqual(p.returncode,0); self.assertIn('No fixture fallback is allowed',p.stdout+p.stderr)
    def test_fixture_not_draft_ready(self):
        out=run('config/project_config.json',False,'fixture',self.fixture()); m=read_csv_records(out['manifest']); self.assertEqual(m[0]['evidence_status'],'fixture_only')
    def test_extracted_unverified_not_draft_ready(self):
        out=run('config/project_config.json',False,'real_public',self.fixture()); m=read_csv_records(out['manifest']); self.assertNotEqual(m[0]['evidence_status'],'evidence_approved')
    def test_hash_helper(self):
        p=subprocess.run(['make',f'hash-file','FILE=data/raw_public/fixtures/ici_active_index_monthly_fixture.csv'],capture_output=True,text=True)
        self.assertEqual(p.returncode,0); h=[ln for ln in p.stdout.splitlines() if len(ln.strip())==64][-1]; self.assertEqual(len(h),64)
    def test_h3_not_promoted(self): m=read_csv_records(run('config/project_config.json',True,'demo',None)['manifest']); self.assertNotIn('H3',m[0]['hypothesis_supported'])
    def test_handoff_context(self):
        run('config/project_config.json',False,'real_public',self.fixture()); handoff_main('config/project_config.json','h1_h2'); ctx=read_json('outputs/whitepaper_handoff/H1_H2_llm_context_pack.json'); self.assertIn('unsupported_claims',ctx); self.assertIn('prohibited_claims',ctx)
    def test_outputs_untracked(self): self.assertIn('outputs/whitepaper_handoff/*', Path('.gitignore').read_text())
    def test_evidence_package_status(self):
        run('config/project_config.json',False,'real_public',self.fixture()); handoff_main('config/project_config.json','h1_h2'); txt=Path('outputs/whitepaper_handoff/H1_H2_evidence_packet.md').read_text(); self.assertIn('not_draft_ready',txt)

if __name__=='__main__': unittest.main()
