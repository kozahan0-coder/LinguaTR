import queue
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from linguatr.controller import Controller


class DownloadActivationTests(unittest.TestCase):
    def state(self,status,result,cancelled):
        q=queue.Queue();q.put((status,result))
        cancel=threading.Event()
        if cancelled:cancel.set()
        return SimpleNamespace(download_queue=q,download_cancel=cancel,
                               download_timer=Mock(),download_busy=True,
                               student=Mock(),changed=Mock(),download_progress='')

    def test_cancel_after_worker_completion_does_not_activate(self):
        b=self.state('ok',('ai','model.gguf'),True)
        Controller._download_poll(b)
        b.student.set.assert_not_called()
        self.assertFalse(b.download_busy)
        self.assertIn('iptal',b.download_progress)

    def test_cancel_engine_after_worker_completion_does_not_activate(self):
        b=self.state('engine',('llama','llama-cli'),True)
        Controller._download_poll(b)
        b.student.set.assert_not_called()
        self.assertFalse(b.download_busy)

    def test_verified_model_activates_normally(self):
        b=self.state('ok',('ai','model.gguf'),False)
        Controller._download_poll(b)
        b.student.set.assert_called_once_with('ai_model','model.gguf')
        self.assertEqual(b.download_progress,'SHA-256 doğrulandı')
