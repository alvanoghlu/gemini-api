import random
import time
from functools import wraps

import httpx2
from google.genai import errors


def retry(max_attempts: int = 3):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)

                except Exception as error:
                    is_retryable = isinstance(
                        error,
                        (
                            errors.ServerError,
                            httpx2.TimeoutException,
                            httpx2.ConnectError,
                        ),
                    ) or (isinstance(error, errors.ClientError) and error.code == 429)

                    if not is_retryable:
                        raise

                    if attempt == max_attempts - 1:
                        raise

                    wait_time = (2**attempt) + random.uniform(0, 1)
                    time.sleep(wait_time)

        return wrapper

    return decorator
