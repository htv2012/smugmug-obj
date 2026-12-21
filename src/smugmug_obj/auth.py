import os

import rauth

from .url import add_auth_params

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


def get_session(
    access: str = "Public", permissions: str = "Read"
) -> rauth.OAuth1Session:
    """
    Get the session for making the API calls.

    This function will displays a URL so the user can authenticate.
    After that, the user will be asked to enter the verifier code.

    :param access: Either "Public" (default) or "Full"
    :param permissions: "Read" (default), "Add", or "Modify"
    """
    if access not in {"Public", "Full"}:
        raise ValueError(f"Expect access to be Public or Full, but got {access!r}")
    if permissions not in {"Read", "Modify", "Add"}:
        raise ValueError(
            f"Expect permissions to be Read, Add, or Modify, but got {permissions!r}"
        )

    smugmug_api_key, smugmug_api_secret = get_secret_from_env()

    service = rauth.OAuth1Service(
        name="hai-sandbox",
        consumer_key=smugmug_api_key,
        consumer_secret=smugmug_api_secret,
        request_token_url="https://secure.smugmug.com/services/oauth/1.0a/getRequestToken",
        access_token_url="https://secure.smugmug.com/services/oauth/1.0a/getAccessToken",
        authorize_url="https://secure.smugmug.com/services/oauth/1.0a/authorize",
        base_url="https://api.smugmug.com/api/v2",
    )

    # request_token and request_token_secret are of type str
    params = {"oauth_callback": "oob"}
    request_token, request_token_secret = service.get_request_token(params=params)

    authorize_url = service.get_authorize_url(request_token)

    url = add_auth_params(authorize_url, access=access, permissions=permissions)
    print("Please navigate to the following URL and bring back the code:")
    print(url)
    verifier = input("Enter the code here: ").strip()

    session = service.get_auth_session(
        request_token=request_token,
        request_token_secret=request_token_secret,
        method="POST",
        data={"oauth_verifier": verifier},
    )
    session.headers["Accept"] = "application/json"

    return session
