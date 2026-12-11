import asyncio
import unittest
import numpy as np
from fastapi.testclient import TestClient
from network_gate import NetworkGate, network_app

TOKEN="a"*32
AUTH={"Authorization":"Bearer "+TOKEN}
def fake(x):
    return np.tile(np.arange(10,dtype=np.float32),(len(x),1))

class HTTP(unittest.TestCase):
    def test_access(self):
        with TestClient(network_app(None,TOKEN,infer=fake)) as c:
            self.assertEqual(c.get("/health").status_code,200)
            for path in ("/ready","/metrics","/prometheus"):
                self.assertEqual(c.get(path).status_code,401)
                self.assertEqual(c.get(path,headers=AUTH).status_code,200)
            self.assertEqual(c.get("/docs",headers=AUTH).status_code,404)
            self.assertEqual(c.get("/openapi.json").status_code,404)
            self.assertEqual(c.post("/predict",json={"pixels":[0]*784}).status_code,401)
            self.assertEqual(c.post("/predict",headers=AUTH,json={"pixels":[0]*784}).json()["class_id"],9)
            self.assertEqual(c.post("/predict",headers=AUTH,json={"pixels":[0]}).status_code,422)
            self.assertEqual(c.post("/predict",headers=AUTH,content=b"x"*8193).status_code,413)
    def test_token(self):
        with self.assertRaises(ValueError):
            network_app(None,"short",infer=fake)

class Async(unittest.IsolatedAsyncioTestCase):
    async def test_deadline_and_admission(self):
        entered=asyncio.Event()
        async def inner(scope,receive,send):
            raise AssertionError("slow body must never reach application")
        gate=NetworkGate(inner,TOKEN,capacity=1,body_timeout=.05)
        scope={"type":"http","path":"/predict","method":"POST","headers":[(b"authorization",("Bearer "+TOKEN).encode())]}
        async def receive():
            entered.set()
            await asyncio.sleep(5)
        async def call():
            messages=[]
            async def send(msg):
                messages.append(msg)
            await gate(scope,receive,send)
            return messages[0]["status"]
        first=asyncio.create_task(call())
        await entered.wait()
        self.assertEqual(await call(),503)
        self.assertEqual(await first,408)
        self.assertEqual(gate.active,0)

if __name__=="__main__":
    unittest.main(verbosity=2)
