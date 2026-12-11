import unittest
from acceptance import parse_status,k
from unittest.mock import patch
class StatusTests(unittest.TestCase):
    def test_missing_metrics(self):
        for status in ({},{"currentMetrics":None},{"currentMetrics":[]}):
            self.assertIsNone(parse_status(status,{})["cpu_percent"])
    def test_cpu_value(self):
        for value in (0,65):
            h={"currentMetrics":[{"resource":{"name":"memory","current":{"averageUtilization":15}}},{"resource":{"name":"cpu","current":{"averageUtilization":value}}}],"currentReplicas":1,"desiredReplicas":2}
            self.assertEqual(parse_status(h,{"readyReplicas":1}),dict(current=1,desired=2,ready=1,cpu_percent=value))
    @patch("acceptance.subprocess.run")
    def test_wait_timeout_forwarded(self,run):
        k("wait","--for=condition=complete","job/hpa-load","--timeout=240s",timeout=260)
        self.assertEqual(run.call_args.kwargs["timeout"],260)
        self.assertEqual(run.call_args.args[0][-1],"--timeout=240s")
if __name__=="__main__":unittest.main()
