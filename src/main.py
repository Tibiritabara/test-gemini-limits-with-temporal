import argparse
import asyncio
import logging

from worker import run_batch_worker, run_standard_worker


def main():
    parser = argparse.ArgumentParser(description="Run a Temporal worker.")
    parser.add_argument(
        "--worker-type",
        choices=["standard", "batch"],
        help="The type of worker to run (standard or batch).",
        required=True,
    )
    parser.add_argument(
        "--max-concurrent-standard-activities",
        type=int,
        default=25,
        help="The maximum number of concurrent activities to run.",
    )
    parser.add_argument(
        "--max-concurrent-batch-activities",
        type=int,
        default=80,
        help="The maximum number of concurrent activities to run.",
    )
    args = parser.parse_args()

    if args.worker_type == "standard":
        asyncio.run(
            run_standard_worker(
                max_concurrent_activities=args.max_concurrent_standard_activities
            )
        )
    elif args.worker_type == "batch":
        asyncio.run(
            run_batch_worker(
                max_concurrent_activities=args.max_concurrent_batch_activities
            )
        )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
