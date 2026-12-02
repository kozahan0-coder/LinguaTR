import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from linguatr.native_invocation import NativeInvocation


class NativePathTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'Öğrenci Deneme'
        self.root.mkdir()
        self.model=self.root/'özel model.gguf'
        self.model.write_bytes(b'GGUF data')

    def test_ai_relative_paths_utf8_prompt(self):
        prompt='Türkçe açıklama: öğrenci İngilizce öğreniyor.'
        with patch('linguatr.native_invocation.shutil.copyfile',side_effect=AssertionError('same-volume copy')):
            x=NativeInvocation(self.root,'ai','llama-cli',['-m',str(self.model),'-p',prompt,'-ngl','0'])
        try:
            self.assertEqual(x.args,['-m','model.gguf','-f','prompt.txt','-ngl','0'])
            self.assertTrue((x.cwd/'model.gguf').samefile(self.model))
            self.assertEqual((x.cwd/'prompt.txt').read_text(encoding='utf-8'),prompt)
        finally:x.close()
        self.assertFalse(x.cwd.exists())
        self.assertEqual(self.model.read_bytes(),b'GGUF data')

    def test_cross_volume_fallback(self):
        with patch('linguatr.native_invocation.os.link',side_effect=OSError('cross-volume')):
            x=NativeInvocation(self.root,'ai','llama-cli',['-m',str(self.model),'-p','hello'])
        try:self.assertEqual((x.cwd/'model.gguf').read_bytes(),self.model.read_bytes())
        finally:x.close()

    def test_whisper_relative_input_and_publish(self):
        wav=self.root/'öğrenci ses.wav';wav.write_bytes(b'wav')
        target=self.root/'sonuç.txt'
        x=NativeInvocation(self.root,'whisper','whisper-cli',['-m',str(self.model),'-f',str(wav),'-of',str(target.with_suffix(''))],target)
        try:
            self.assertEqual(x.args,['-m','model.bin','-f','input.wav','-of','result'])
            x.result.write_text('English transcript',encoding='utf-8')
            x.publish()
            self.assertEqual(target.read_text(),'English transcript')
            with self.assertRaises(FileExistsError):x.publish()
        finally:x.close()

    def test_piper_model_config_data_output(self):
        exe=self.root/'piper.exe';exe.touch()
        data=self.root/'espeak-ng-data';data.mkdir();(data/'data').write_bytes(b'voice data')
        cfg=self.root/'ses.json';cfg.write_text('{}')
        target=self.root/'ses.wav'
        x=NativeInvocation(self.root,'piper',exe,['--model',str(self.model),'--config',str(cfg),'--output_file',str(target)],target)
        try:
            self.assertEqual(x.args,['--model','voice.onnx','--config','voice.onnx.json','--output_file','result.wav','--espeak_data','espeak-ng-data'])
            self.assertEqual((x.cwd/'espeak-ng-data/data').read_bytes(),b'voice data')
            x.result.write_bytes(b'wave');x.publish();self.assertEqual(target.read_bytes(),b'wave')
        finally:x.close()

    def test_missing_input_cleanup(self):
        with self.assertRaises(FileNotFoundError):
            NativeInvocation(self.root,'ai','llama-cli',['-m',str(self.root/'missing'),'-p','hello'])
        self.assertFalse(list(self.root.glob('native-*')))

    def test_low_space_cleanup(self):
        from types import SimpleNamespace
        with patch('linguatr.native_invocation.os.link',side_effect=OSError('cross-volume')), patch('linguatr.native_invocation.shutil.disk_usage',return_value=SimpleNamespace(free=0)):
            with self.assertRaisesRegex(ValueError,'disk'):
                NativeInvocation(self.root,'ai','llama-cli',['-m',str(self.model),'-p','hello'])
        self.assertFalse(list(self.root.glob('native-*')))
