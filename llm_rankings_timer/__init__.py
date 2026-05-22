"""
Azure Function: LLM Rankings Timer Trigger
Generates a CSV of top 20 LLMs every 24 hours and stores it in Azure Blob Storage.
"""

import logging
import os
from datetime import datetime

import azure.functions as func

from .llm_data_fetcher import LLMDataFetcher
from .blob_storage import BlobStorageClient


def main(timer: func.TimerRequest) -> None:
    """
    Timer-triggered function that runs every 24 hours to fetch and store
    the top 20 LLMs rankings.
    """
    utc_timestamp = datetime.utcnow().isoformat()

    if timer.past_due:
        logging.warning("The timer is past due!")

    logging.info(f"LLM Rankings timer trigger started at {utc_timestamp}")

    try:
        # Fetch top 20 LLMs
        fetcher = LLMDataFetcher()
        llm_rankings = fetcher.get_top_llms(limit=20)

        if not llm_rankings:
            logging.error("No LLM data retrieved")
            return

        # Generate CSV content
        csv_content = fetcher.to_csv(llm_rankings)

        # Upload to Azure Blob Storage
        connection_string = os.environ.get("AZURE_STORAGE_CONNECTION_STRING")
        container_name = os.environ.get("OUTPUT_CONTAINER_NAME", "llm-rankings")
        blob_name = os.environ.get("OUTPUT_BLOB_NAME", "top_20_llms.csv")

        if not connection_string:
            logging.error("AZURE_STORAGE_CONNECTION_STRING not configured")
            return

        storage_client = BlobStorageClient(connection_string)
        storage_client.upload_csv(container_name, blob_name, csv_content)

        # Also save a timestamped version for historical tracking
        timestamped_blob_name = f"history/top_20_llms_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
        storage_client.upload_csv(container_name, timestamped_blob_name, csv_content)

        logging.info(f"Successfully updated LLM rankings at {utc_timestamp}")
        logging.info(f"Stored {len(llm_rankings)} LLMs to {container_name}/{blob_name}")

    except Exception as e:
        logging.error(f"Error updating LLM rankings: {str(e)}")
        raise
