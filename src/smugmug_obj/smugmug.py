import functools
import time

from loguru import logger

from .auth import get_session

API_URL = "https://api.smugmug.com"


def u(uri: str):
    if not uri.startswith(API_URL):
        return f"{API_URL}/{uri.remove_prefix('/')}"
    return uri


class Node:
    def __init__(self, session, uri: str):
        self.session = session
        self.uri = uri

    def __repr__(self):
        node = self.raw_json["Response"]["Node"]
        if node["IsRoot"]:
            return "<RootNode>"
        return f"<{node['Name']} {node['Uri']}>"

    @functools.cached_property
    def raw_json(self):
        resp = self.session.get(u(self.uri), params={})
        resp.raise_for_status()
        return resp.json()

    @property
    def has_children(self):
        return self.raw_json["Response"]["Node"]["HasChildren"]

    def iter_children(self):
        if not self.has_children:
            return

        uri = self.raw_json["Response"]["Node"]["Uris"]["ChildNodes"]["Uri"]
        while uri is not None:
            logger.debug(f"{uri=}")
            resp = self.session.get(u(uri), params={})
            resp.raise_for_status()
            data = resp.json()["Response"]

            for json_data in data["Node"]:
                yield Node(self.session, json_data["Uri"])

            uri = data.get("Pages", {}).get("NextPage")

    def __iter__(self):
        return self.iter_children()


class Smug:
    @functools.cached_property
    def session(self):
        logger.info("Getting a session")
        return get_session(access="Full")

    @functools.cached_property
    def root(self):
        # Get authuser
        resp = self.session.get(u("/api/v2!authuser"), params={})
        resp.raise_for_status()
        auth_user_data = resp.json()

        root_uri = auth_user_data["Response"]["User"]["Uris"]["Node"]["Uri"]
        logger.debug(f"{root_uri=}")
        return Node(session=self.session, uri=root_uri)
