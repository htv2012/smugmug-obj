import functools

from loguru import logger

from .auth import get_session


def u(uri: str):
    return f"https://api.smugmug.com/api/v2{uri}"


class Root:
    def __init__(self, session, uri: str):
        self.session = session
        self.uri = uri


class Smug:
    @functools.cached_property
    def session(self):
        logger.info("Getting a session")
        return get_session(access="Full")

    @functools.cached_property
    def root(self):
        # Get authuser
        resp = self.session.get(u("!authuser"), params={})
        resp.raise_for_status()
        auth_user_data = resp.json()

        root_uri = auth_user_data["Response"]["User"]["Uris"]["Node"]["Uri"]
        logger.debug(f"{root_uri=}")
        return Root(session=self.session, uri=root_uri)
