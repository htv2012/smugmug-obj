from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import rauth
from loguru import logger

from .secret import get_secret_from_env


def add_auth_params(auth_url, access=None, permissions=None):
    if access is None and permissions is None:
        return auth_url
    parts = urlsplit(auth_url)
    query = parse_qsl(parts.query, True)
    if access is not None:
        query.append(("Access", access))
    if permissions is not None:
        query.append(("Permissions", permissions))
    return urlunsplit(
        (parts.scheme, parts.netloc, parts.path, urlencode(query, True), parts.fragment)
    )


def get_session(access: str = "Public", permissions: str = "Read"):
    smugmug_api_key, smugmug_api_secret = get_secret_from_env()
    logger.debug(f"{smugmug_api_key=}")
    logger.debug(f"{smugmug_api_secret}")

    service = rauth.OAuth1Service(
        name="hai-sandbox",
        consumer_key=smugmug_api_key,
        consumer_secret=smugmug_api_secret,
        request_token_url="https://secure.smugmug.com/services/oauth/1.0a/getRequestToken",
        access_token_url="https://secure.smugmug.com/services/oauth/1.0a/getAccessToken",
        authorize_url="https://secure.smugmug.com/services/oauth/1.0a/authorize",
        base_url="httsp://api.smugmug.com/api/v2",
    )

    # request_token and request_token_secret are of type str
    params = {"oauth_callback": "oob"}
    request_token, request_token_secret = service.get_request_token(params=params)
    logger.debug(f"{request_token=}")
    logger.debug(f"{request_token_secret=}")

    authorize_url = service.get_authorize_url(request_token)
    logger.debug(f"{authorize_url=}")

    url = add_auth_params(authorize_url, access=access, permissions=permissions)
    print("Please navigate to the following URL and bring back the code:")
    print(url)
    verifier = input("Enter the code here: ").strip()

    access_token, access_token_secret = service.get_access_token(
        request_token, request_token_secret, params={"oauth_verifier": verifier}
    )
    logger.debug(f"{access_token=}")
    logger.debug(f"{access_token_secret=}")

    session = rauth.OAuth1Session(
        consumer_key=service.consumer_key,
        consumer_secret=service.consumer_secret,
        access_token=access_token,
        access_token_secret=access_token_secret,
    )
    session.headers["Accept"] = "application/json"

    return session
