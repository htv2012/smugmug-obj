# src/smugmug_obj/smugmug.py
import functools
import time
from collections.abc import Iterator
from typing import Any
from urllib.parse import parse_qsl, urlsplit, urlunsplit

import rauth
import requests
from loguru import logger

from .auth import get_session

SMUGMUG_ORIGIN = "https://api.smugmug.com"


def u(uri: str) -> str:
    if uri.startswith(("http://", "https://")):
        return uri
    if not uri.startswith("/"):
        uri = f"/{uri}"
    return f"{SMUGMUG_ORIGIN}{uri}"


def _request_json(
    session: rauth.OAuth1Session,
    uri: str,
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    full_url = u(uri)
    parts = urlsplit(full_url)

    merged_params = dict(parse_qsl(parts.query, keep_blank_values=True))
    if params:
        merged_params.update({k: v for k, v in params.items() if v is not None})

    base_url = urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
    resp = session.get(base_url, params=merged_params)
    resp.raise_for_status()
    return resp.json()


class Node:
    def __init__(
        self,
        session: rauth.OAuth1Session,
        uri: str,
        delay_seconds: float = 10.0,
    ) -> None:
        self.session = session
        self.uri = uri
        self.delay_seconds = delay_seconds

    def __repr__(self) -> str:
        try:
            node = self.raw_json["Response"]["Node"]
            if node.get("IsRoot"):
                return "<RootNode>"
            return f"<{node.get('Name', '?')} {node.get('Uri', self.uri)}>"
        except (requests.RequestException, OSError, KeyError, TypeError, ValueError):
            return f"<Node uri={self.uri!r}>"

    @functools.cached_property
    def raw_json(self) -> dict[str, Any]:
        return _request_json(self.session, self.uri)

    @property
    def node_data(self) -> dict[str, Any]:
        return self.raw_json["Response"]["Node"]

    @property
    def has_children(self) -> bool:
        return bool(self.node_data.get("HasChildren"))

    def iter_children(self) -> Iterator["Node"]:
        if not self.has_children:
            return

        child_node = self.node_data.get("Uris", {}).get("ChildNodes")
        if not child_node:
            return

        uri: str | None = child_node.get("Uri")
        seen: set[str] = set()

        while uri is not None:
            if uri in seen:
                logger.warning(f"Stopping pagination loop on repeated URI: {uri}")
                break
            seen.add(uri)

            logger.debug(f"{uri=}")
            payload = _request_json(self.session, uri)
            data = payload.get("Response", {})

            pages = data.get("Pages") or {}
            logger.debug(
                f"Pages: total={pages.get('Total')} count={pages.get('Count')} "
                f"start={pages.get('Start')} next={pages.get('NextPage')}"
            )

            nodes = data.get("Node") or []
            if isinstance(nodes, dict):
                nodes = [nodes]

            for json_data in nodes:
                yield Node(
                    self.session,
                    json_data["Uri"],
                    delay_seconds=self.delay_seconds,
                )

            uri = pages.get("NextPage")
            if uri is not None and self.delay_seconds > 0:
                time.sleep(self.delay_seconds)

    def __iter__(self) -> Iterator["Node"]:
        return self.iter_children()


class Smug:
    def __init__(
        self,
        session: rauth.OAuth1Session | None = None,
        delay_seconds: float = 10.0,
    ) -> None:
        self._injected_session = session
        self.delay_seconds = delay_seconds

    @functools.cached_property
    def session(self) -> rauth.OAuth1Session:
        if self._injected_session is not None:
            return self._injected_session
        logger.info("Getting a session")
        return get_session(access="Full")

    @functools.cached_property
    def root(self) -> Node:
        auth_user_data = _request_json(self.session, "/api/v2!authuser")
        root_uri = auth_user_data["Response"]["User"]["Uris"]["Node"]["Uri"]
        logger.debug(f"{root_uri=}")
        return Node(
            session=self.session,
            uri=root_uri,
            delay_seconds=self.delay_seconds,
        )
