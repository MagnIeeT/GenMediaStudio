import unittest
from unittest.mock import patch, MagicMock
from app.brand_kit import create_brand_kit, get_brand_kit, get_all_brand_kits, update_brand_kit, delete_brand_kit, BrandKit, BrandKitColors, LogoSet

class TestBrandKit(unittest.TestCase):

    @patch('app.brand_kit.brand_kits_collection')
    def test_create_brand_kit(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.get.return_value.exists = False

        brand_kit_data = {
            "id": "test-kit",
            "name": "Test Kit",
            "colors": {"primary_color": "#ffffff", "secondary_color": "#000000", "accent_color": "#ff0000"},
            "logo_set": {
                "horizontal_dark": "http://example.com/logo_hd.png",
                "horizontal_light": "http://example.com/logo_hl.png",
                "vertical_dark": "http://example.com/logo_vd.png",
                "vertical_light": "http://example.com/logo_vl.png",
                "square_dark": "http://example.com/logo_sd.png",
                "square_light": "http://example.com/logo_sl.png"
            },
            "font_family": "http://example.com/font.css",
            "web_source": "http://example.com"
        }
        brand_kit = BrandKit(**brand_kit_data)

        result = create_brand_kit(brand_kit)

        mock_collection.document.assert_called_with("test-kit")
        mock_doc_ref.set.assert_called_with(brand_kit.dict())
        self.assertEqual(result, brand_kit)

    @patch('app.brand_kit.brand_kits_collection')
    def test_get_brand_kit(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_snapshot = MagicMock()
        mock_doc_ref.get.return_value = mock_doc_snapshot
        mock_doc_snapshot.exists = True
        brand_kit_data = {
            "id": "test-kit",
            "name": "Test Kit",
            "colors": {"primary_color": "#ffffff", "secondary_color": "#000000", "accent_color": "#ff0000"},
            "logo_set": {
                "horizontal_dark": "http://example.com/logo_hd.png",
                "horizontal_light": "http://example.com/logo_hl.png",
                "vertical_dark": "http://example.com/logo_vd.png",
                "vertical_light": "http://example.com/logo_vl.png",
                "square_dark": "http://example.com/logo_sd.png",
                "square_light": "http://example.com/logo_sl.png"
            },
            "font_family": "http://example.com/font.css",
            "web_source": "http://example.com"
        }
        mock_doc_snapshot.to_dict.return_value = brand_kit_data

        result = get_brand_kit("test-kit")

        mock_collection.document.assert_called_with("test-kit")
        self.assertIsInstance(result, BrandKit)
        self.assertEqual(result.id, "test-kit")

if __name__ == '__main__':
    unittest.main()
