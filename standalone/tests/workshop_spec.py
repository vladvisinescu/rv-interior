"""Offline publication safeguards. No write to a user's Workshop directory."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import prepare_workshop as draft

class DraftTests(unittest.TestCase):
    def test_art_and_metadata(self):
        self.assertEqual(draft.media().name,'preview.png')
        text=(draft.ART/'workshop.txt').read_text()
        self.assertIn('visibility=private',text)
        self.assertNotIn('\nid=',text)

    def test_preserve_workshop_folder_and_reject_unreviewed_build(self):
        with tempfile.TemporaryDirectory() as work:
            root=Path(work)
            staged=root/'candidate'
            payload=staged/draft.MOD
            (payload/'42').mkdir(parents=True)
            (payload/'common').mkdir()
            (payload/'42/mod.info').write_text('id=NomadWheels')
            (payload/'common/test.lua').write_text('return 1')
            dest=root/'Workshop'/draft.MOD
            report=json.loads((draft.ART/'review.json').read_text())
            with patch.object(draft,'review',return_value=report):
                draft.prepare(staged,dest)
                draft.prepare(staged,dest)
                self.assertEqual(len(draft.checksums(dest)),5)
                meta=dest/'workshop.txt'
                meta.write_text('id=123\nvisibility=private\n')
                before=draft.checksums(dest)
                with self.assertRaises(FileExistsError):draft.prepare(staged,dest)
                self.assertEqual(draft.checksums(dest),before)
            with patch.object(draft,'review',return_value={'zip_sha256':'invalid'}):
                with self.assertRaises(ValueError):draft.prepare(staged,dest)
                self.assertEqual(draft.checksums(dest),before)
