"""
Retrieve APIKey and APISecret
"""

import os

KEY_VAR = "SMUGMUG_API_KEY"
SECRET_VAR = "SMUGMUG_API_SECRET"


def get_secret_from_env():
    """
    Get key and secret from environment variables.

    :return: (key, secret)
    :raise: RuntimeError if environment variables not found
    """
    key = os.getenv(KEY_VAR)
    secret = os.getenv(SECRET_VAR)
    if not key or not secret:
        raise RuntimeError(
            f"Please set the environment variables {KEY_VAR} and {SECRET_VAR}"
        )

    return key, secret
