import functools
from collections.abc import Iterator
from typing import Any

import rauth
from loguru import logger

from .auth import get_session
from .url import build_url_and_params


class Node:
    def __init__(
        self,
        session: rauth.OAuth1Session,
        uri: str,
    ) -> None:
        self.session = session
        self.uri = uri

    def __repr__(self) -> str:
        return f"<Node uri={self.uri!r}>"

    @functools.cached_property
    def payload(self) -> dict[str, Any]:
        url, params = build_url_and_params(self.uri)
        resp = self.session.get(url, params=params)
        resp.raise_for_status()
        payload = resp.json()
        return payload

    @property
    def name(self) -> str:
        if self.payload["Response"]["Node"]["IsRoot"]:
            return "<Root>"
        return self.payload["Response"]["Node"]["Name"]

    @property
    def node_type(self) -> str:
        return self.payload["Response"]["Node"]["Type"]

    @property
    def has_children(self) -> bool:
        return bool(self.payload["Response"]["Node"].get("HasChildren"))

    def iter_children(self) -> Iterator["Node"]:
        if not self.has_children:
            return

        # todo: replace the series of .get() with a single call
        uri: str | None = (
            self.payload["Response"]["Node"]
            .get("Uris", {})
            .get("ChildNodes", {})
            .get("Uri")
        )
        while uri is not None:
            logger.debug(f"{uri=}")
            url, params = build_url_and_params(uri)
            resp = self.session.get(url, params=params)
            resp.raise_for_status()
            data = resp.json().get("Response", {})

            pages = data.get("Pages", {})
            logger.debug(
                f"Pages: total={pages.get('Total')} count={pages.get('Count')} "
                f"start={pages.get('Start')} next={pages.get('NextPage')}"
            )

            nodes = data.get("Node", [])
            if isinstance(nodes, dict):
                nodes = [nodes]

            for json_data in nodes:
                yield Node(
                    self.session,
                    json_data["Uri"],
                )

            uri = pages.get("NextPage")

    def __iter__(self) -> Iterator["Node"]:
        return self.iter_children()


class Smug:
    def __init__(
        self,
        session: rauth.OAuth1Session | None = None,
    ) -> None:
        self._injected_session = session

    @functools.cached_property
    def session(self) -> rauth.OAuth1Session:
        if self._injected_session is not None:
            return self._injected_session
        logger.info("Getting a session")
        return get_session(access="Full")

    @functools.cached_property
    def root(self) -> Node:
        url, params = build_url_and_params("/api/v2!authuser")
        # todo: limit the payload received
        resp = self.session.get(url, params=params)
        resp.raise_for_status()

        auth_user_data = resp.json()
        root_uri = auth_user_data["Response"]["User"]["Uris"]["Node"]["Uri"]
        logger.debug(f"{root_uri=}")
        return Node(session=self.session, uri=root_uri)
