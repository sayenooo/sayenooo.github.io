import unittest
from acceptance import parse_status
class StatusTests(unittest.TestCase):
    def test_missing_metrics(self):
        for status in ({},{"currentMetrics":None},{"currentMetrics":[]}):
            self.assertIsNone(parse_status(status,{})["cpu_percent"])
    def test_cpu_value(self):
        for value in (0,65):
            h={"currentMetrics":[{"resource":{"name":"memory","current":{"averageUtilization":15}}},{"resource":{"name":"cpu","current":{"averageUtilization":value}}}],"currentReplicas":1,"desiredReplicas":2}
            self.assertEqual(parse_status(h,{"readyReplicas":1}),dict(current=1,desired=2,ready=1,cpu_percent=value))
if __name__=="__main__":unittest.main()
