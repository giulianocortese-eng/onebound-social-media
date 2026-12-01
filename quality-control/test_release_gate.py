import hashlib, json, tempfile, unittest
from pathlib import Path
from PIL import Image
from release_gate import release

class ReleaseGateTest(unittest.TestCase):
    def test_staging_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            frame=root/"frame.png"
            Image.new("RGB",(1080,1350)).save(frame)
            m={"format":"feed","caption":"Test #onebound","template":2,
               "font":"Instrument Sans","visual_review":True,"template_approved":True,
               "cta":"Projekt starten – Link in Bio","frames":[{"path":"frame.png",
               "sha256":hashlib.sha256(frame.read_bytes()).hexdigest()}]}
            p=root/"manifest.json"
            p.write_text(json.dumps(m))
            with self.assertRaisesRegex(AssertionError,"Staging only"):
                release(p)
            m["caption"]="Test"
            p.write_text(json.dumps(m))
            with self.assertRaisesRegex(AssertionError,"Exactly one #onebound"):
                release(p)
            m["caption"]="Test #onebound"
            m["template"]=10
            p.write_text(json.dumps(m))
            with self.assertRaisesRegex(AssertionError,"Template not approved in registry"):
                release(p)

if __name__=="__main__":
    unittest.main()
