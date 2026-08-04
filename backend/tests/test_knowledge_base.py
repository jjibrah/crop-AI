import json
from pathlib import Path
import unittest

from app.routes.prediction import normalize_class_name
from app.services.disease_predictor import PLANT_VILLAGE_CLASSES


BACKEND_DIR = Path(__file__).resolve().parents[1]
CATALOG_PATH = BACKEND_DIR / "app" / "knowledge" / "plant_diseases_v1.json"


class KnowledgeBaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))

    def test_catalog_has_one_entry_for_every_model_class(self) -> None:
        catalog_classes = [entry["class_name"] for entry in self.catalog]
        self.assertEqual(len(catalog_classes), len(set(catalog_classes)))
        self.assertEqual(set(catalog_classes), set(PLANT_VILLAGE_CLASSES))

    def test_catalog_entries_have_required_safe_content(self) -> None:
        required_fields = {
            "class_name", "crop", "disease", "cause", "symptoms", "next_steps",
            "prevention", "severity", "recommended_action", "warning",
        }
        for entry in self.catalog:
            self.assertTrue(required_fields.issubset(entry))
            self.assertTrue(entry["warning"])

    def test_plantvillage_labels_are_normalized(self) -> None:
        self.assertEqual(normalize_class_name("Tomato___Late_blight"), ("Tomato", "Late blight"))
        self.assertEqual(
            normalize_class_name("Pepper,_bell___Bacterial_spot"),
            ("Bell pepper", "Bacterial spot"),
        )


if __name__ == "__main__":
    unittest.main()
