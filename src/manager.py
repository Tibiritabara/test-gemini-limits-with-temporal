import json

from pydantic import BaseModel, Field

from clients import get_valkey_client
from dto import BatchGeminiJob


class BatchManager(BaseModel):
    """
    Valkey based solution to manage the number of active batch jobs.

    Attributes:
        max_concurrent_activities: The maximum number of concurrent activities to run
    """

    max_concurrent_activities: int = Field(
        description="The maximum number of concurrent activities to run",
        default=90,
    )

    def create_entry(self, batch_job: BatchGeminiJob):
        with get_valkey_client() as client:
            client.set(
                f"batch_jobs:{batch_job.job_id}",
                json.dumps(batch_job.model_dump()),
            )

    def get_entry(self, batch_job_id: str):
        with get_valkey_client() as client:
            entry = client.get(f"batch_jobs:{batch_job_id}")
            if entry:
                return json.loads(entry)
            return None

    def delete_entry(self, batch_job_id: str):
        with get_valkey_client() as client:
            client.delete(f"batch_jobs:{batch_job_id}")

    def update_entry(self, batch_job: BatchGeminiJob):
        with get_valkey_client() as client:
            client.set(
                f"batch_jobs:{batch_job.job_id}",
                json.dumps(batch_job.model_dump()),
            )

    def count_entries(self):
        with get_valkey_client() as client:
            return len(list(client.scan_iter("batch_jobs:*")))

    def is_available(self):
        return self.count_entries() < self.max_concurrent_activities
