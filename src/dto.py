import random
import uuid

from google.genai.types import JobState
from pydantic import BaseModel, Field

PROMPTS = [
    "Write an essay on the topic of the history of the universe",
    "Write a short email about the weather in London",
    "Write an essay about the latest news in asia",
    "Write a short email about the weather in Tokyo",
    "Write an essay about the latest news in europe",
    "Write a short email about the weather in Paris",
    "Write an essay about the latest news in africa",
    "Write a short email about the weather in Lagos",
    "Write an essay about the latest news in south america",
]

BATCH_PROMPTS = [
    "Count numbers from 1 to 10",
    "Count numbers from 11 to 20",
    "Count numbers from 21 to 30",
    "Count numbers from 31 to 40",
    "Count numbers from 41 to 50",
    "Count numbers from 51 to 60",
    "Count numbers from 61 to 70",
    "Count numbers from 71 to 80",
    "Count numbers from 81 to 90",
]

# I need to generate a set of 50 randomized prompts from the batch prompts list
RANDOMIZED_BATCH_PROMPTS = random.choices(BATCH_PROMPTS, k=50)


class GeminiWorkflowInput(BaseModel):
    model: str = "gemini-2.5-pro"
    prompt: str = Field(
        description="The prompt to generate content for",
        default=random.choice(PROMPTS),
    )
    temperature: float = 0.7


class BatchGeminiWorkflowInput(BaseModel):
    job_id: str = Field(
        description="The job id of the batch job",
        default=str(uuid.uuid4()),
    )
    model: str = "gemini-2.5-pro"
    prompts: list[str] = Field(
        description="The prompts to generate content for",
        default=RANDOMIZED_BATCH_PROMPTS,
    )
    temperature: float = 0.7


class GeminiWorkflowOutput(BaseModel):
    """
    Expected output object and attributes

    Attributes:
        title: The title of the content
        content: The content of the content
    """

    title: str = Field(description="The title of the content")
    content: str = Field(description="The content of the content")


class BatchGeminiJob(BatchGeminiWorkflowInput):
    """
    Expected output object and attributes

    Attributes:
        name (str | None): The name of the batch job
        state (JobState | None): The state of the batch job
        is_queued (bool): Whether the batch job is queued
    """

    name: str | None = Field(
        description="The name of the batch job",
        default=None,
    )
    state: JobState | None = Field(
        description="The state of the batch job",
        default=None,
    )
    is_queued: bool = Field(
        description="Whether the batch job is queued",
        default=False,
    )


class BatchGeminiJobOutput(BatchGeminiJob):
    """
    Expected output object and attributes

    Attributes:
        outputs: The outputs of the workflows
    """

    outputs: list[GeminiWorkflowOutput] = Field(
        description="The outputs of the workflows"
    )
