import unittest
from pathlib import Path
from linguatr import __version__,DISPLAY_VERSION,DEB_VERSION,WINDOWS_FILE_VERSION
from linguatr.tutor import MODES

ROOT=Path(__file__).resolve().parents[1]


class FinalIdentityTests(unittest.TestCase):
    def test_versions(self):
        self.assertEqual(__version__,'9.0.0')
        self.assertEqual(DEB_VERSION,__version__)
        self.assertEqual(WINDOWS_FILE_VERSION,__version__+'.0')
        self.assertEqual(DISPLAY_VERSION,'.'.join(__version__.split('.')[:2]))

    def test_packaging_and_profile_identity(self):
        nsi=(ROOT/'packaging/windows.nsi').read_text(encoding='utf-8')
        self.assertIn('DisplayVersion" "${APP_VERSION}"',nsi)
        self.assertIn('LinguaTR9Beta',nsi)
        self.assertIn('Programs\\LinguaTR9',nsi)
        self.assertIn("setApplicationName('LinguaTR9Alpha')",(ROOT/'main.py').read_text(encoding='utf-8'))

    def test_conversation_language_instruction(self):
        self.assertIn('English',MODES['conversation'])
        self.assertIn('Turkish',MODES['lesson'])
