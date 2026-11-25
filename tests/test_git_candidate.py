"""Local Git/package boundary checks; no network or model execution."""
import contextlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
EXCLUDED={'.git','__pycache__','qa','local-outputs','.local','.venv','venv'}


@unittest.skipUnless(shutil.which('git'),'Git CLI is needed for local repository checks.')
class GitCandidateTests(unittest.TestCase):
    @contextlib.contextmanager
    def candidate(self):
        qa=ROOT/'qa'
        qa.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='git-checker-',dir=qa) as temporary:
            parent=Path(temporary).resolve()
            self.assertTrue(parent.is_relative_to(qa.resolve()))
            project=parent/'project'
            shutil.copytree(ROOT,project,ignore=lambda _,names:[n for n in names if n in EXCLUDED])
            yield project,parent

    def git(self,project,*args):
        return subprocess.run(['git','-C',str(project),*args],check=True,
                              capture_output=True,text=True,encoding='utf-8').stdout

    def check(self,project):
        return subprocess.run([sys.executable,'-B','scripts/check_candidate.py'],cwd=project,
                              capture_output=True,text=True,encoding='utf-8')

    def test_source_archive_does_not_claim_publication_status(self):
        with self.candidate() as (project,_):
            result=self.check(project)
            self.assertEqual(result.returncode,0,result.stderr)
            receipt=json.loads(result.stdout)
            self.assertFalse(receipt['git_repository'])
            self.assertIn('Not verified',receipt['publication_status'])

    def test_repository_and_configured_remote_need_no_network(self):
        with self.candidate() as (project,_):
            self.git(project,'init','-b','codex/local-test')
            self.git(project,'add','.')
            self.git(project,'remote','add','review','https://example.invalid/owner/project.git')
            result=self.check(project)
            self.assertEqual(result.returncode,0,result.stderr)
            receipt=json.loads(result.stdout)
            self.assertTrue(receipt['git_repository'])
            self.assertTrue(receipt['git_remote_configured'])
            self.assertEqual(receipt['git_index_paths_checked'],receipt['candidate_files'])
            self.assertNotIn('example.invalid',result.stdout)
            self.assertIn('Not verified',receipt['publication_status'])

    def test_forced_tracking_of_ignored_artifacts_is_rejected(self):
        with self.candidate() as (project,_):
            self.git(project,'init','-b','codex/local-test')
            for relative in ['qa/disposable.txt','.local/disposable-model.gguf']:
                with self.subTest(path=relative):
                    artifact=project/relative
                    artifact.parent.mkdir(parents=True,exist_ok=True)
                    artifact.write_text('Synthetic disposable probe, no data or credentials.',encoding='utf-8')
                    self.git(project,'add','-f','--',relative)
                    result=self.check(project)
                    self.assertNotEqual(result.returncode,0)
                    self.assertIn('Tracked entry is outside',result.stderr)
                    self.git(project,'rm','--cached','--',relative)

    def test_git_file_metadata_is_supported(self):
        with self.candidate() as (project,parent):
            self.git(project,'init','-b','codex/local-test','--separate-git-dir',str(parent/'metadata'))
            self.assertTrue((project/'.git').is_file())
            result=self.check(project)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertTrue(json.loads(result.stdout)['git_repository'])


if __name__=='__main__':
    unittest.main()
