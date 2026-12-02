import unittest
from unittest.mock import patch
from linguatr.dxgi_inventory import AdapterDesc,adapter_record,windows_gpus
from linguatr.hardware import amd_profile,retry_on_cpu,cli_settings,inventory
from pathlib import Path


class HardwareAcceptance(unittest.TestCase):
    def test_dxgi_12g_not_truncated(self):
        d=AdapterDesc();d.vendor=0x1002;d.description='AMD Radeon test';d.device=0x1234
        d.dedicated_video=12*1024**3;d.shared_system=16*1024**3
        r=adapter_record(d)
        self.assertEqual(r['vendor'],'AMD')
        self.assertEqual(r['vram'],12*1024**3)
        self.assertEqual(r['sharedRam'],16*1024**3)

    def test_software_remote_ignored(self):
        d=AdapterDesc()
        for flag in (1,2,3):
            d.flags=flag
            self.assertIsNone(adapter_record(d))

    def test_live_inventory(self):
        h=inventory(Path(__file__).parent)
        self.assertIsInstance(h['vulkanLoader'],bool)
        self.assertIsInstance(h['gpus'],list)
        for g in h['gpus']:
            self.assertGreaterEqual(g['vram'],0)
            self.assertIn(g['source'],('DXGI','DRM'))

    def test_amd_no_loader_safe_cpu(self):
        h={'gpus':[{'vendor':'AMD','vram':12*1024**3}],
           'available':8*1024**3,'recommendedThreads':6,'vulkanLoader':False}
        self.assertEqual(amd_profile(h),(6,4096,0))
        h['vulkanLoader']=True
        self.assertEqual(amd_profile(h),(6,4096,36))

    def test_no_shared_memory_as_vram(self):
        h={'gpus':[{'vendor':'AMD','vram':0,'sharedRam':16*1024**3}],
           'available':4*1024**3,'recommendedThreads':4,'vulkanLoader':True}
        self.assertEqual(amd_profile(h),(4,2048,0))

    def test_fallback_once_and_no_mutation(self):
        args=['-m','model.gguf','-ngl','36']
        retry=retry_on_cpu(args,True,False,True)
        self.assertEqual(retry,['-m','model.gguf','-ngl','0'])
        self.assertEqual(args[-1],'36')
        self.assertIsNone(retry_on_cpu(retry,False,False,True))
        self.assertIsNone(retry_on_cpu(args,False,False,True))

    def test_no_retry_on_success_or_cancel(self):
        args=['-ngl','36']
        self.assertIsNone(retry_on_cpu(args,True,True,True))
        self.assertIsNone(retry_on_cpu(args,True,False,False))
        self.assertIsNone(retry_on_cpu(['-ngl','0'],True,False,True))

    def test_context_integer_only(self):
        with self.assertRaises(ValueError):cli_settings(4,4096.0,0)
