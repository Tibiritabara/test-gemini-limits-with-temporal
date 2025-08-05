from typing import cast

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from datetime import timedelta

    from google.genai.types import JobState

    from activities import (
        get_batch_gemini_activity,
        poll_batch_gemini_activity,
        standard_gemini_activity,
        start_batch_gemini_activity,
    )
    from dto import (
        BatchGeminiJob,
        BatchGeminiJobOutput,
        BatchGeminiWorkflowInput,
        GeminiWorkflowInput,
        GeminiWorkflowOutput,
    )
    from settings import TaskQueue


@workflow.defn()
class TestStandardGeminiWorkflow:
    @workflow.run
    async def run(
        self,
    ) -> GeminiWorkflowOutput:
        return await workflow.execute_activity(
            standard_gemini_activity,
            GeminiWorkflowInput(),
            start_to_close_timeout=timedelta(minutes=10),
            retry_policy=RetryPolicy(
                maximum_attempts=3,
            ),
        )


@workflow.defn()
class TestBatchGeminiWorkflow:
    @workflow.run
    async def run(
        self,
    ) -> BatchGeminiJobOutput:
        while True:
            job = await workflow.execute_activity(
                start_batch_gemini_activity,
                BatchGeminiWorkflowInput(),
                start_to_close_timeout=timedelta(minutes=10),
                retry_policy=RetryPolicy(
                    maximum_attempts=3,
                ),
                task_queue=TaskQueue.BATCH.value,
            )
            if job.is_queued:
                break
            await workflow.sleep(timedelta(seconds=10))
            continue

        job = cast(BatchGeminiJob, job)

        while job.state != JobState.JOB_STATE_SUCCEEDED:
            job = await workflow.execute_activity(
                poll_batch_gemini_activity,
                job,
                start_to_close_timeout=timedelta(minutes=10),
                retry_policy=RetryPolicy(
                    initial_interval=timedelta(seconds=30),  # Start with 30s delay
                    maximum_interval=timedelta(minutes=5),  # Max 5min between retries
                    backoff_coefficient=2.0,
                    maximum_attempts=10,
                ),
            )
            if job.state == JobState.JOB_STATE_FAILED:
                raise Exception("Batch job failed")

        return await workflow.execute_activity(
            get_batch_gemini_activity,
            job,
            start_to_close_timeout=timedelta(minutes=10),
            retry_policy=RetryPolicy(
                maximum_attempts=3,
            ),
        )
