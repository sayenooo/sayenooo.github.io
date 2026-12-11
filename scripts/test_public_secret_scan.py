import tempfile,subprocess,unittest
from pathlib import Path
from public_secret_scan import scan
class Scanner(unittest.TestCase):
    def test_redacted(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            subprocess.run(["git","init","-q",d],check=True)
            secret="gh"+"p_"+"X"*36
            (p/"sample.txt").write_text("prefix\n"+secret)
            (p/"binary.bin").write_bytes(b"\0hello")
            (p/"clean.txt").write_text("API_KEY = os.environ.get('API_KEY')")
            subprocess.run(["git","-C",d,"add","."],check=True)
            subprocess.run(["git","-C",d,"-c","user.name=Test","-c","user.email=test@example.invalid","commit","-qm","fixture"],check=True)
            r=scan(p);self.assertEqual(r["tracked"],3);self.assertEqual(r["text_scanned"],2)
            self.assertEqual(r["skipped_binary"],1)
            self.assertEqual(r["findings"],[{"path":"sample.txt","line":2,"rule":"github-token"}])
            self.assertNotIn(secret,str(r))
if __name__=="__main__":unittest.main()
