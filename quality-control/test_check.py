import copy, hashlib, json, tempfile, unittest
from pathlib import Path
from PIL import Image
from check import check

class PublicationQA(unittest.TestCase):
    def test_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            frame=root/"frame.png"
            Image.new("RGB",(1080,1350)).save(frame)
            m={"format":"feed","caption":"Test #onebound","template":2,
               "font":"Instrument Sans","visual_review":True,"template_approved":True,
               "cta":"Projekt starten – Link in Bio","frames":[{"path":"frame.png",
               "sha256":hashlib.sha256(frame.read_bytes()).hexdigest()}]}
            manifest=root/"manifest.json"
            def run(data):
                manifest.write_text(json.dumps(data))
                check(manifest)
            run(m)
            for key,value in [("caption","Test"),("caption","#onebound #onebound"),
                              ("caption","#oneboundextra"),("font","Other"),
                              ("visual_review",False),("template_approved",False),
                              ("template",11),("format","unknown"),("frames",[])]:
                with self.subTest(key=key,value=value):
                    bad=copy.deepcopy(m)
                    bad[key]=value
                    with self.assertRaises(AssertionError): run(bad)
            bad=copy.deepcopy(m)
            bad["frames"][0]["sha256"]="invalid"
            with self.assertRaises(AssertionError): run(bad)
            bad=copy.deepcopy(m)
            bad["frames"][0].update(product="roomly",source_sha256="unknown",demo_disclosure_reviewed=True)
            bad["approved_source_hashes"]=["approved"]
            with self.assertRaises(AssertionError): run(bad)
            bad["approved_source_hashes"]=["unknown"]
            bad["frames"][0]["demo_disclosure_reviewed"]=False
            with self.assertRaises(AssertionError): run(bad)
            Image.new("RGB",(100,100)).save(frame)
            m["frames"][0]["sha256"]=hashlib.sha256(frame.read_bytes()).hexdigest()
            with self.assertRaises(AssertionError): run(m)

if __name__=="__main__":
    unittest.main()
