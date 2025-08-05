from temporalio import activity, workflow

with workflow.unsafe.imports_passed_through():
    import json
    import uuid
    from typing import cast

    from google.genai.client import Client as GenaiClient
    from google.genai.types import BatchJob
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_google_vertexai import ChatVertexAI

    from dto import (
        BatchGeminiJob,
        BatchGeminiJobOutput,
        BatchGeminiWorkflowInput,
        GeminiWorkflowInput,
        GeminiWorkflowOutput,
    )
    from manager import BatchManager
    from settings import env


# Gemini Activity Function: Standard Gemini API Call Activity
@activity.defn()
def standard_gemini_activity(input_obj: GeminiWorkflowInput) -> str:
    """
    Generates content for a single prompt using the Gemini API.

    Args:
        input_obj (GeminiWorkflowInput): The input object containing the prompt to generate content for.

    Returns:
        (str): The generated content.
    """
    activity.heartbeat("Initializing Standar Gemini Request")
    google_genai_client = ChatGoogleGenerativeAI(
        api_key=env.GEMINI_API_KEY,
        model=input_obj.model,
    ).with_structured_output(GeminiWorkflowOutput)
    vertex_ai_client = ChatVertexAI(
        credentials=env.vertex_ai_credentials,
        model=input_obj.model,
    ).with_structured_output(GeminiWorkflowOutput)
    activity.heartbeat("Generating Content")

    llm = google_genai_client.with_fallbacks([vertex_ai_client])
    response = llm.invoke(input_obj.prompt)
    activity.heartbeat("Content Generated")
    return response.content


@activity.defn()
def start_batch_gemini_activity(
    input_obj: BatchGeminiWorkflowInput,
) -> BatchGeminiJob:
    """
    Receives a list of prompts and starts a batch job to generate content for each prompt.

    Args:
        input_obj (BatchGeminiWorkflowInput): The input object containing the prompts to generate content for.

    Returns:
        (BatchGeminiJob): The output of the batch job.
    """
    activity.logger.info("Initialising Batch Gemini Requests")
    batch_manager = BatchManager()

    # Check if the batch job already exists
    if batch_manager.get_entry(input_obj.job_id) is not None:
        activity.logger.info(f"Batch job {input_obj.job_id} already exists")
        batch_job = BatchGeminiJob(**batch_manager.get_entry(input_obj.job_id))
        return batch_job

    # Check if there are spots available in the queue
    if not batch_manager.is_available():
        activity.logger.info("Batch manager is not available yet")
        return BatchGeminiJob(
            **input_obj.model_dump(),
            is_queued=False,
        )

    # Create the batch job
    batch_job = BatchGeminiJob(
        **input_obj.model_dump(),
        is_queued=True,
    )
    batch_manager.create_entry(
        batch_job,
    )
    llm = GenaiClient(api_key=env.GEMINI_API_KEY.get_secret_value())
    inline_requests = [
        {
            "contents": [{"parts": [{"text": prompt}], "role": "user"}],
            "config": {
                "response_mime_type": "application/json",
                "response_schema": GeminiWorkflowOutput,
            },
        }
        for prompt in input_obj.prompts
    ]
    job_name = f"batch-gemini-activity-{uuid.uuid4()}"
    activity.logger.info(f"Starting batch Gemini job: {job_name}")
    job = llm.batches.create(
        model=input_obj.model,
        src=inline_requests,
        config={
            "display_name": job_name,
        },
    )
    job = cast(BatchJob, job)
    activity.logger.info(f"Batch Gemini job created: {job.name}")

    batch_job.name = job.name
    batch_job.state = job.state.name

    # Update the batch job entry in Valkey
    batch_manager.update_entry(
        batch_job,
    )

    # Finally return the batch job
    return batch_job


@activity.defn()
def poll_batch_gemini_activity(input_obj: BatchGeminiJob) -> BatchGeminiJob:
    """
    Polls the Gemini API until the job is marked as done.

    Args:
        job_name (str): The name of the batch job to poll.

    Returns:
        (BatchGeminiJob): The output of the batch job.
    """
    activity.logger.info(f"Polling batch Gemini job: {input_obj.name}")
    llm = GenaiClient(api_key=env.GEMINI_API_KEY.get_secret_value())
    job = llm.batches.get(name=input_obj.name)
    job = cast(BatchJob, job)
    activity.logger.info(
        f"Batch Gemini job state: {job.state.name}, job name: {job.name}"
    )
    input_obj.state = job.state.name
    batch_manager = BatchManager()
    batch_manager.update_entry(input_obj)
    return input_obj


@activity.defn()
def get_batch_gemini_activity(
    input_obj: BatchGeminiJob,
) -> BatchGeminiJobOutput:
    """
    Gets the output of a batch Gemini job.

    Args:
        input_obj (BatchGeminiJob): The input object containing the name of the batch job to get the output for.

    Returns:
        (BatchGeminiJobOutput): The output of the batch job.
    """
    activity.logger.info(f"Getting batch Gemini job: {input_obj.name}")
    llm = GenaiClient(api_key=env.GEMINI_API_KEY.get_secret_value())
    job = llm.batches.get(name=input_obj.name)
    job = cast(BatchJob, job)
    outputs = [
        GeminiWorkflowOutput(**json.loads(response.response.text))
        for response in job.dest.inlined_responses
    ]
    casted_outputs = cast(list[GeminiWorkflowOutput], outputs)
    activity.logger.info(f"Batch gemini job output type: {type(casted_outputs)}")
    activity.logger.info(f"Batch Gemini job outputs: {casted_outputs}")
    batch_manager = BatchManager()
    batch_manager.delete_entry(input_obj.job_id)
    return BatchGeminiJobOutput(
        **input_obj.model_dump(exclude={"state"}),
        outputs=casted_outputs,
        state=job.state.name,
    )
