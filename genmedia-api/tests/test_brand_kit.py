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
    BrandKitUpdate,
)
from google.cloud import firestore


class TestBrandKit(unittest.TestCase):
    def setUp(self):
        self.team_id = "test-team"
        self.brand_kit_data = {
            "name": "Test Kit",
            "colors": {
                "primary_color": "#ffffff",
                "secondary_color": "#000000",
                "accent_color": "#ff0000",
            },
            "logo_set": {
                "primary_logo": "http://example.com/logo_hd.png",
                "secondary_logo": "http://example.com/logo_hl.png",
            },
            "font_family": "http://example.com/font.css",
            "web_source": "http://example.com",
        }
        self.brand_kit_create = BrandKitCreate(**self.brand_kit_data)
        self.brand_kit_id = "test-kit"
        self.brand_kit = BrandKit(id=self.brand_kit_id, **self.brand_kit_data)
        self.brand_kit_update = BrandKitUpdate(name="New Name")

        # This mock will be passed to the functions that need it.
        self.mock_db_client = MagicMock(spec=firestore.Client)
        self.mock_collection = MagicMock(spec=firestore.CollectionReference)
        mock_teams_collection = MagicMock(spec=firestore.CollectionReference)
        mock_team_document = MagicMock(spec=firestore.DocumentReference)

        self.mock_db_client.collection.return_value = mock_teams_collection
        mock_teams_collection.document.return_value = mock_team_document
        mock_team_document.collection.return_value = self.mock_collection

    @patch("app.brand_kit.get_brand_kit")
    def test_create_brand_kit_success(self, mock_get_brand_kit):
        mock_doc_ref = MagicMock()
        self.mock_collection.document.return_value = mock_doc_ref
        mock_get_brand_kit.return_value = self.brand_kit

        result = create_brand_kit(
            team_id=self.team_id,
            brand_kit_create=self.brand_kit_create,
            db=self.mock_db_client,
        )

        mock_doc_ref.create.assert_called_once()
        call_args = mock_doc_ref.create.call_args[0][0]
        self.assertEqual(call_args["created_at"], firestore.SERVER_TIMESTAMP)
        self.assertEqual(result, self.brand_kit)
        mock_get_brand_kit.assert_called_with(
            self.team_id, mock_get_brand_kit.call_args[0][1], self.mock_db_client
        )

    @patch("app.brand_kit.get_brand_kit")
    def test_create_brand_kit_not_found_after_creation(self, mock_get_brand_kit):
        mock_doc_ref = MagicMock()
        self.mock_collection.document.return_value = mock_doc_ref
        mock_get_brand_kit.return_value = None

        with self.assertRaises(ValueError):
            create_brand_kit(
                team_id=self.team_id,
                brand_kit_create=self.brand_kit_create,
                db=self.mock_db_client,
            )

    def test_create_brand_kit_already_exists(self):
        mock_doc_ref = MagicMock()
        self.mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.create.side_effect = Conflict("Brand kit already exists")

        with self.assertRaises(ValueError):
            create_brand_kit(
                team_id=self.team_id,
                brand_kit_create=self.brand_kit_create,
                db=self.mock_db_client,
            )

    def test_get_brand_kit_found(self):
        mock_doc_ref = MagicMock()
        self.mock_collection.document.return_value = mock_doc_ref
        mock_doc_snapshot = MagicMock()
        mock_doc_ref.get.return_value = mock_doc_snapshot
        mock_doc_snapshot.exists = True
        mock_doc_snapshot.to_dict.return_value = self.brand_kit.model_dump()

        result = get_brand_kit(
            team_id=self.team_id,
            brand_kit_id=self.brand_kit_id,
            db=self.mock_db_client,
        )

        self.mock_collection.document.assert_called_with(self.brand_kit_id)
        self.assertIsInstance(result, BrandKit)
        self.assertEqual(result.id, self.brand_kit_id)

    def test_get_brand_kit_not_found(self):
        mock_doc_ref = MagicMock()
        self.mock_collection.document.return_value = mock_doc_ref
        mock_doc_snapshot = MagicMock()
        mock_doc_ref.get.return_value = mock_doc_snapshot
        mock_doc_snapshot.exists = False

        result = get_brand_kit(
            team_id=self.team_id,
            brand_kit_id=self.brand_kit_id,
            db=self.mock_db_client,
        )

        self.assertIsNone(result)

    def test_get_all_brand_kits(self):
        mock_doc_snapshot = MagicMock()
        mock_doc_snapshot.to_dict.return_value = self.brand_kit.model_dump()

        # Mock the chained calls for pagination
        mock_query = self.mock_collection.limit.return_value
        mock_query_offset = mock_query.offset.return_value
        mock_query_offset.stream.return_value = [mock_doc_snapshot]

        result = get_all_brand_kits(team_id=self.team_id, db=self.mock_db_client)

        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)
        self.mock_collection.limit.assert_called_with(10)  # Default page_size
        mock_query.offset.assert_called_with(0)  # Default page=1

    @patch("app.brand_kit.get_brand_kit")
    @patch("app.brand_kit.update_brand_kit_transaction")
    def test_update_brand_kit_success(
        self, mock_update_transaction, mock_get_brand_kit
    ):
        mock_transaction = MagicMock(spec=firestore.Transaction)
        self.mock_db_client.transaction.return_value = mock_transaction

        updated_brand_kit = self.brand_kit.model_copy(update={"name": "New Name"})
        mock_update_transaction.return_value = True
        mock_get_brand_kit.return_value = updated_brand_kit

        result = update_brand_kit(
            team_id=self.team_id,
            brand_kit_id=self.brand_kit_id,
            brand_kit_update=updated_brand_kit,
            db_client=self.mock_db_client,
        )

        self.assertEqual(result.name, "New Name")
        mock_get_brand_kit.assert_called_with(
            self.team_id, self.brand_kit_id, self.mock_db_client
        )

    @patch("app.brand_kit.update_brand_kit_transaction")
    def test_update_brand_kit_not_found(self, mock_update_transaction):
        mock_transaction = MagicMock(spec=firestore.Transaction)
        self.mock_db_client.transaction.return_value = mock_transaction
        mock_update_transaction.return_value = None

        result = update_brand_kit(
            team_id=self.team_id,
            brand_kit_id=self.brand_kit_id,
            brand_kit_update=self.brand_kit_update,
            db_client=self.mock_db_client,
        )

        self.assertIsNone(result)

    def test_delete_brand_kit_success(self):
        mock_doc_ref = MagicMock()
        self.mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.get.return_value.exists = True

        result = delete_brand_kit(
            team_id=self.team_id,
            brand_kit_id=self.brand_kit_id,
            db=self.mock_db_client,
        )

        mock_doc_ref.delete.assert_called_once()
        self.assertTrue(result)

    def test_delete_brand_kit_not_found(self):
        mock_doc_ref = MagicMock()
        self.mock_collection.document.return_value = mock_doc_ref
        mock_doc_ref.get.return_value.exists = False

        result = delete_brand_kit(
            team_id=self.team_id,
            brand_kit_id=self.brand_kit_id,
            db=self.mock_db_client,
        )

        mock_doc_ref.delete.assert_not_called()
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
