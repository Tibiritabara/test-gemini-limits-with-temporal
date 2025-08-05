import argparse
import asyncio
import uuid

from temporalio.client import Client
from tqdm import tqdm

from settings import TaskQueue, env
from workflows import TestBatchGeminiWorkflow


async def main(n_standard_workflows: int, n_batch_workflows: int):
    """
    Asynchronously runs a specified number of standard and batch workflows.

    This function connects to a Temporal client and executes a given number of
    standard and batch workflows. It uses tqdm to display progress bars for
    the submission of each type of workflow.

    Args:
        n_standard_workflows: The number of standard workflows to execute.
        n_batch_workflows: The number of batch workflows to execute.
    """
    print(f"Running {n_standard_workflows} standard workflows")
    client = await Client.connect(
        env.TEMPORAL_HOST,
        namespace=env.TEMPORAL_NAMESPACE,
        api_key=env.TEMPORAL_API_KEY.get_secret_value(),
        tls=env.TEMPORAL_API_KEY.get_secret_value() != "local",
    )

    # for _ in tqdm(range(n_standard_workflows), desc="Submitting standard workflows"):
    #     await client.start_workflow(
    #         TestStandardGeminiWorkflow.run,
    #         id=f"standard-workflow-{uuid.uuid4()}",
    #         task_queue=TaskQueue.STANDARD.value,
    #     )

    print(f"Running {n_batch_workflows} batch workflows")
    for _ in tqdm(range(n_batch_workflows), desc="Submitting batch workflows"):
        await client.start_workflow(
            TestBatchGeminiWorkflow.run,
            id=f"batch-workflow-{uuid.uuid4()}",
            task_queue=TaskQueue.BATCH.value,
        )

    print("Done")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run standard and batch workflows.")
    parser.add_argument(
        "--n-standard-workflows",
        type=int,
        default=2000,
        help="Number of standard workflows to run.",
    )
    parser.add_argument(
        "--n-batch-workflows",
        type=int,
        default=1,
        help="Number of batch workflows to run.",
    )
    args = parser.parse_args()
    asyncio.run(
        main(
            n_standard_workflows=args.n_standard_workflows,
            n_batch_workflows=args.n_batch_workflows,
        )
    )
