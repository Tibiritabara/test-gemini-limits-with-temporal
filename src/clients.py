from collections.abc import Generator
from contextlib import contextmanager

import valkey.asyncio as valkey

from settings import env


@contextmanager
def get_valkey_client() -> Generator[valkey.Valkey]:
    """
    Create a Valkey client for the given environment.
    """
    client: valkey.Valkey | None = None
    try:
        client = valkey.Valkey(
            host=env.CACHE_HOST,
            port=env.CACHE_PORT,
            password=env.CACHE_AUTH_TOKEN.get_secret_value(),
            decode_responses=False,  # We need binary data
            ssl=False,
        )
        yield client
    finally:
        if client:
            client.close()
