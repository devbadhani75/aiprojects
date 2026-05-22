"""
Azure Blob Storage client for uploading CSV files.
"""

import logging
from azure.storage.blob import BlobServiceClient, ContentSettings


class BlobStorageClient:
    """Client for interacting with Azure Blob Storage."""

    def __init__(self, connection_string: str):
        """
        Initialize the Blob Storage client.

        Args:
            connection_string: Azure Storage account connection string
        """
        self.blob_service_client = BlobServiceClient.from_connection_string(
            connection_string
        )

    def ensure_container_exists(self, container_name: str) -> None:
        """
        Create the container if it doesn't exist.

        Args:
            container_name: Name of the blob container
        """
        try:
            container_client = self.blob_service_client.get_container_client(
                container_name
            )
            if not container_client.exists():
                container_client.create_container()
                logging.info(f"Created container: {container_name}")
        except Exception as e:
            logging.error(f"Error ensuring container exists: {e}")
            raise

    def upload_csv(
        self,
        container_name: str,
        blob_name: str,
        csv_content: str
    ) -> str:
        """
        Upload CSV content to Azure Blob Storage.

        Args:
            container_name: Name of the blob container
            blob_name: Name of the blob (file name in storage)
            csv_content: CSV content as string

        Returns:
            URL of the uploaded blob
        """
        self.ensure_container_exists(container_name)

        blob_client = self.blob_service_client.get_blob_client(
            container=container_name,
            blob=blob_name
        )

        content_settings = ContentSettings(
            content_type="text/csv",
            content_encoding="utf-8"
        )

        blob_client.upload_blob(
            csv_content.encode("utf-8"),
            overwrite=True,
            content_settings=content_settings
        )

        logging.info(f"Uploaded CSV to {container_name}/{blob_name}")
        return blob_client.url
