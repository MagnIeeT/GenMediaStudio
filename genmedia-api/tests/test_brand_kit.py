import unittest
from unittest.mock import patch, MagicMock
from google.api_core.exceptions import Conflict
from app.brand_kit import (
    create_brand_kit, 
    get_brand_kit, 
    get_all_brand_kits, 
    update_brand_kit, 
    delete_brand_kit, 
    BrandKit
)

class TestBrandKit(unittest.TestCase):

    def setUp(self):
        self.brand_kit_data = {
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
        self.brand_kit = BrandKit(**self.brand_kit_data)

    @patch('app.brand_kit.brand_kits_collection')
    def test_create_brand_kit_success(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref

        result = create_brand_kit(self.brand_kit)

        mock_collection.document.assert_called_with("test-kit")
        mock_doc_ref.create.assert_called_with(self.brand_kit.dict())
        self.assertEqual(result, self.brand_kit)

    @patch('app.brand_kit.brand_kits_collection')
    def test_create_brand_kit_already_exists(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.create.side_effect = Conflict("Brand kit already exists")

        with self.assertRaises(ValueError):
            create_brand_kit(self.brand_kit)

    @patch('app.brand_kit.brand_kits_collection')
    def test_get_brand_kit_found(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_snapshot = MagicMock()
        mock_doc_ref.get.return_value = mock_doc_snapshot
        mock_doc_snapshot.exists = True
        mock_doc_snapshot.to_dict.return_value = self.brand_kit_data

        result = get_brand_kit("test-kit")

        mock_collection.document.assert_called_with("test-kit")
        self.assertIsInstance(result, BrandKit)
        self.assertEqual(result.id, "test-kit")

    @patch('app.brand_kit.brand_kits_collection')
    def test_get_brand_kit_not_found(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_snapshot = MagicMock()
        mock_doc_ref.get.return_value = mock_doc_snapshot
        mock_doc_snapshot.exists = False

        result = get_brand_kit("test-kit")

        self.assertIsNone(result)

    @patch('app.brand_kit.brand_kits_collection')
    def test_get_all_brand_kits(self, mock_collection):
        mock_doc_snapshot = MagicMock()
        mock_doc_snapshot.to_dict.return_value = self.brand_kit_data
        mock_collection.stream.return_value = [mock_doc_snapshot]

        result = get_all_brand_kits()

        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].id, "test-kit")

    @patch('app.brand_kit.db.transaction')
    @patch('app.brand_kit.update_brand_kit_transaction')
    def test_update_brand_kit_success(self, mock_update_transaction, mock_transaction):
        mock_transaction.return_value = MagicMock()
        updated_brand_kit = self.brand_kit.copy(update={"name": "New Name"})
        mock_update_transaction.return_value = updated_brand_kit

        result = update_brand_kit("test-kit", updated_brand_kit)

        self.assertEqual(result.name, "New Name")

    @patch('app.brand_kit.db.transaction')
    @patch('app.brand_kit.update_brand_kit_transaction')
    def test_update_brand_kit_not_found(self, mock_update_transaction, mock_transaction):
        mock_transaction.return_value = MagicMock()
        mock_update_transaction.return_value = None

        result = update_brand_kit("test-kit", self.brand_kit)

        self.assertIsNone(result)

    @patch('app.brand_kit.brand_kits_collection')
    def test_delete_brand_kit_success(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.get.return_value.exists = True

        result = delete_brand_kit("test-kit")

        mock_doc_ref.delete.assert_called_once()
        self.assertTrue(result)

    @patch('app.brand_kit.brand_kits_collection')
    def test_delete_brand_kit_not_found(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.get.return_value.exists = False

        result = delete_brand_kit("test-kit")

        mock_doc_ref.delete.assert_not_called()
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()