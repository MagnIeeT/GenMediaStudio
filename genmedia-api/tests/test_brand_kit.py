import unittest
from unittest.mock import patch, MagicMock
from google.api_core.exceptions import Conflict
from app.brand_kit import (
    create_brand_kit,
    get_brand_kit,
    get_all_brand_kits,
    update_brand_kit,
    delete_brand_kit,
    BrandKit,
    BrandKitCreate,
)
from google.cloud import firestore


class TestBrandKit(unittest.TestCase):
    def setUp(self):
        self.brand_kit_data = {
            "name": "Test Kit",
            "colors": {
                "primary_color": "#ffffff",
                "secondary_color": "#000000",
                "accent_color": "#ff0000",
            },
            "logo_set": {
                "horizontal_dark": "http://example.com/logo_hd.png",
                "horizontal_light": "http://example.com/logo_hl.png",
                "vertical_dark": "http://example.com/logo_vd.png",
                "vertical_light": "http://example.com/logo_vl.png",
                "square_dark": "http://example.com/logo_sd.png",
                "square_light": "http://example.com/logo_sl.png",
            },
            "font_family": "http://example.com/font.css",
            "web_source": "http://example.com",
        }
        self.brand_kit_create = BrandKitCreate(**self.brand_kit_data)
        self.brand_kit_id = "test-kit"
        self.brand_kit = BrandKit(id=self.brand_kit_id, **self.brand_kit_data)

    @patch("app.brand_kit.get_brand_kit")
    @patch("app.brand_kit.brand_kits_collection")
    def test_create_brand_kit_success(self, mock_collection, mock_get_brand_kit):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref

        # Mock the return of get_brand_kit to simulate re-fetching the data
        mock_get_brand_kit.return_value = self.brand_kit

        result = create_brand_kit(self.brand_kit_create)

        # Check that a document is created with the server timestamp
        mock_doc_ref.create.assert_called_once()
        call_args = mock_doc_ref.create.call_args[0][0]
        self.assertIn("created_at", call_args)
        self.assertIn("last_updated_at", call_args)
        self.assertEqual(call_args["created_at"], firestore.SERVER_TIMESTAMP)

        # Check that the returned object is the one from get_brand_kit
        self.assertEqual(result, self.brand_kit)

    @patch("app.brand_kit.get_brand_kit")
    @patch("app.brand_kit.brand_kits_collection")
    def test_create_brand_kit_not_found_after_creation(
        self, mock_collection, mock_get_brand_kit
    ):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref

        # Mock the return of get_brand_kit to simulate not finding the data
        mock_get_brand_kit.return_value = None

        with self.assertRaises(ValueError):
            create_brand_kit(self.brand_kit_create)

    @patch("app.brand_kit.brand_kits_collection")
    def test_create_brand_kit_already_exists(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.create.side_effect = Conflict("Brand kit already exists")

        with self.assertRaises(ValueError):
            create_brand_kit(self.brand_kit_create)

    @patch("app.brand_kit.brand_kits_collection")
    def test_get_brand_kit_found(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_snapshot = MagicMock()
        mock_doc_ref.get.return_value = mock_doc_snapshot
        mock_doc_snapshot.exists = True

        # Add id to the data returned by to_dict
        brand_kit_dict = self.brand_kit.model_dump()
        mock_doc_snapshot.to_dict.return_value = brand_kit_dict

        result = get_brand_kit(self.brand_kit_id)

        mock_collection.document.assert_called_with(self.brand_kit_id)
        self.assertIsInstance(result, BrandKit)
        self.assertEqual(result.id, self.brand_kit_id)

    @patch("app.brand_kit.brand_kits_collection")
    def test_get_brand_kit_not_found(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_snapshot = MagicMock()
        mock_doc_ref.get.return_value = mock_doc_snapshot
        mock_doc_snapshot.exists = False

        result = get_brand_kit(self.brand_kit_id)

        self.assertIsNone(result)

    @patch("app.brand_kit.brand_kits_collection")
    def test_get_all_brand_kits(self, mock_collection):
        mock_doc_snapshot = MagicMock()
        mock_doc_snapshot.to_dict.return_value = self.brand_kit.model_dump()
        mock_collection.stream.return_value = [mock_doc_snapshot]

        result = get_all_brand_kits()

        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].id, self.brand_kit_id)

    @patch("app.brand_kit.get_brand_kit")
    @patch("app.brand_kit.db.transaction")
    @patch("app.brand_kit.update_brand_kit_transaction")
    def test_update_brand_kit_success(
        self, mock_update_transaction, mock_transaction, mock_get_brand_kit
    ):
        mock_transaction_obj = MagicMock()
        mock_transaction.return_value = mock_transaction_obj

        updated_brand_kit = self.brand_kit.model_copy(update={"name": "New Name"})

        # Simulate that the transaction was successful
        mock_update_transaction.return_value = True
        # Simulate re-fetching the updated kit
        mock_get_brand_kit.return_value = updated_brand_kit

        result = update_brand_kit(self.brand_kit_id, updated_brand_kit)

        self.assertEqual(result.name, "New Name")
        mock_get_brand_kit.assert_called_with(self.brand_kit_id)

    @patch("app.brand_kit.db.transaction")
    @patch("app.brand_kit.update_brand_kit_transaction")
    def test_update_brand_kit_not_found(
        self, mock_update_transaction, mock_transaction
    ):
        mock_transaction_obj = MagicMock()
        mock_transaction.return_value = mock_transaction_obj
        mock_update_transaction.return_value = None

        result = update_brand_kit(self.brand_kit_id, self.brand_kit)

        self.assertIsNone(result)

    @patch("app.brand_kit.brand_kits_collection")
    def test_delete_brand_kit_success(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.get.return_value.exists = True

        result = delete_brand_kit(self.brand_kit_id)

        mock_doc_ref.delete.assert_called_once()
        self.assertTrue(result)

    @patch("app.brand_kit.brand_kits_collection")
    def test_delete_brand_kit_not_found(self, mock_collection):
        mock_doc_ref = MagicMock()
        mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.get.return_value.exists = False

        result = delete_brand_kit(self.brand_kit_id)

        mock_doc_ref.delete.assert_not_called()
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
