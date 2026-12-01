import hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import Mock,patch
from PIL import Image
from handoff import handoff
class HandoffTest(unittest.TestCase):
    def test_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"manifest.json"
            f=p.parent/"frame.png"
            Image.new("RGB",(1080,1350)).save(f)
            m={"format":"feed","caption":"Test #onebound","template":2,"font":"Instrument Sans","visual_review":True,"template_approved":True,"cta":"Projekt starten – Link in Bio","frames":[{"path":"frame.png","sha256":hashlib.sha256(f.read_bytes()).hexdigest()}]}
            p.write_text(json.dumps(m))
            schedule=Mock()
            with self.assertRaisesRegex(AssertionError,"Staging only"):
                handoff(p,schedule)
            schedule.assert_not_called()
            m["caption"]="Test"
            p.write_text(json.dumps(m))
            with self.assertRaises(AssertionError):
                handoff(p,schedule)
            schedule.assert_not_called()
    def test_mock_success(self):
        schedule=Mock(return_value={"id":"mock-only"})
        with patch("handoff.release",return_value=None):
            self.assertEqual(handoff("fixture",schedule),{"id":"mock-only"})
        schedule.assert_called_once_with("fixture")
if __name__=="__main__":
    unittest.main()
