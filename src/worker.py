import concurrent.futures

from temporalio.client import Client
from temporalio.contrib.pydantic import pydantic_data_converter
from temporalio.worker import Worker

from activities import (
    execute_batch_gemini_activity,
    standard_gemini_activity,
)
from settings import TaskQueue, env
from workflows import TestBatchGeminiWorkflow, TestStandardGeminiWorkflow


async def run_standard_worker(max_concurrent_activities: int = 25) -> None:
    client: Client = await Client.connect(
        env.TEMPORAL_HOST,
        data_converter=pydantic_data_converter,
        namespace=env.TEMPORAL_NAMESPACE,
        api_key=env.TEMPORAL_API_KEY.get_secret_value(),
        tls=env.TEMPORAL_API_KEY.get_secret_value() != "local",
    )

    with concurrent.futures.ThreadPoolExecutor() as activity_executor:
        worker = Worker(
            client,
            activity_executor=activity_executor,
            task_queue=TaskQueue.STANDARD.value,
            max_task_queue_activities_per_second=max_concurrent_activities,
            workflows=[TestStandardGeminiWorkflow],
            activities=[
                standard_gemini_activity,
            ],
        )

        print(f"Running standard worker on task queue {TaskQueue.STANDARD.value}")
        await worker.run()


async def run_batch_worker(max_concurrent_activities: int = 10) -> None:
    client: Client = await Client.connect(
        env.TEMPORAL_HOST,
        data_converter=pydantic_data_converter,
        namespace=env.TEMPORAL_NAMESPACE,
        api_key=env.TEMPORAL_API_KEY.get_secret_value(),
        tls=env.TEMPORAL_API_KEY.get_secret_value() != "local",
    )

    with concurrent.futures.ThreadPoolExecutor(
        max_workers=max_concurrent_activities
    ) as activity_executor:
        worker = Worker(
            client,
            activity_executor=activity_executor,
            task_queue=TaskQueue.BATCH.value,
            max_concurrent_local_activities=max_concurrent_activities,
            workflows=[TestBatchGeminiWorkflow],
            activities=[
                execute_batch_gemini_activity,
            ],
        )
        print(f"Running batch worker on task queue {TaskQueue.BATCH.value}")
        await worker.run()
