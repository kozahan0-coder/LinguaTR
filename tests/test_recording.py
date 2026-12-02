import tempfile,unittest,wave
from pathlib import Path
from linguatr.recording import write_pcm16
class RecordingTests(unittest.TestCase):
    def test_pcm_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.wav';raw=b'\x10\x02'*16000;self.assertEqual(write_pcm16(p,raw,16000,1),1)
            with wave.open(str(p),'rb') as f:self.assertEqual((f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes()),(1,2,16000,16000));self.assertEqual(f.readframes(16000),raw)
    def test_invalid(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.wav'
            for raw,rate,ch in [(b'',16000,1),(b'x'*16000,0,1),(b'x'*16000,16000,5)]:
                with self.assertRaises(ValueError):write_pcm16(p,raw,rate,ch)
            self.assertFalse(p.exists())
