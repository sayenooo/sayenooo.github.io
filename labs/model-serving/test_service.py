import asyncio,threading,time,unittest
import numpy as np
from fastapi.testclient import TestClient
from fastapi import HTTPException
from app import create_app,Batcher,MODEL_SHA
def fake(x):
    return np.tile(np.arange(10,dtype=np.float32),(len(x),1))
class HttpTests(unittest.TestCase):
    def test_http(self):
        with TestClient(create_app(infer=fake,max_batch=1,wait_ms=0)) as c:
            self.assertEqual(c.get("/ready").json()["model_sha256"],MODEL_SHA)
            p={"pixels":[0]*784}
            self.assertEqual(c.post("/predict",json=p).json()["class_id"],9)
            for bad in ({"pixels":[0]}, {"pixels":[True]*784},{"pixels":[256]*784},{**p,"extra":1}):
                self.assertEqual(c.post("/predict",json=bad).status_code,422)
            self.assertEqual(c.post("/predict",content=b"x"*8193,headers={"content-type":"application/json"}).status_code,413)
            self.assertEqual(c.post("/predict",content="x").status_code,415)
            self.assertEqual(c.get("/metrics").json()["completed"],1)
class AsyncTests(unittest.IsolatedAsyncioTestCase):
    async def test_batch(self):
        b=Batcher(fake,4,10,8);b.task=asyncio.create_task(b.run())
        try:
            x=np.zeros((1,28,28),np.float32)
            r=await asyncio.gather(*(b.submit(x) for _ in range(4)))
            self.assertEqual([a["class_id"] for a in r],[9]*4)
            self.assertEqual(b.stats["batches"],1);self.assertEqual(b.stats["max_batch_observed"],4)
        finally:
            b.task.cancel()
            with self.assertRaises(asyncio.CancelledError):await b.task
    async def test_overload_and_deadline(self):
        entered=threading.Event();release=threading.Event()
        def blocked(x):
            entered.set();release.wait(2);return fake(x)
        b=Batcher(blocked,1,0,1,.1);b.task=asyncio.create_task(b.run())
        x=np.zeros((1,28,28),np.float32)
        a=asyncio.create_task(b.submit(x))
        try:
            self.assertTrue(await asyncio.to_thread(entered.wait,1))
            q=asyncio.create_task(b.submit(x));await asyncio.sleep(0)
            with self.assertRaises(HTTPException) as e:await b.submit(x)
            self.assertEqual(e.exception.status_code,503)
            r=await asyncio.gather(a,q,return_exceptions=True)
            self.assertEqual([v.status_code for v in r],[504,504])
            self.assertEqual(b.stats["timed_out"],2)
        finally:
            release.set();b.task.cancel()
            with self.assertRaises(asyncio.CancelledError):await b.task
if __name__=="__main__":unittest.main()
