import functools
from collections.abc import Iterator
from typing import Any

import rauth

from .auth import get_session
from .jsonlib import get_value
from .url import build_url_and_params


class Node:
    def __init__(self, session: rauth.OAuth1Session, uri: str) -> None:
        self.session = session
        self.uri = uri

    def __repr__(self) -> str:
        return f"<Node uri={self.uri!r}>"

    @functools.cached_property
    def _payload(self) -> dict[str, Any]:
        url, params = build_url_and_params(self.uri)
        resp = self.session.get(url, params=params)
        resp.raise_for_status()
        payload = resp.json()
        return payload

    def payload(self, path: str, *, default: Any = None):
        """A wrapper for get_value."""
        return get_value(self._payload, path, default=default)

    @property
    def name(self) -> str:
        if self.payload("Response.Node.IsRoot"):
            return "<Root>"
        return self.payload("Response.Node.Name", default="<No Name>")

    @property
    def node_type(self) -> str:
        """Return 'Folder' or 'Album'."""
        return self.payload("Response.Node.Type")

    @property
    def has_children(self) -> bool:
        return self.payload("Response.Node.HasChildren", default=False)

    def iter_children(self) -> Iterator["Node"]:
        if not self.has_children:
            return

        uri: str | None = self.payload("Response.Node.Uris.ChildNodes.Uri")
        while uri is not None:
            url, params = build_url_and_params(uri)
            resp = self.session.get(url, params=params)
            resp.raise_for_status()
            data = resp.json().get("Response", {})

            nodes = data.get("Node", [])
            if isinstance(nodes, dict):
                nodes = [nodes]

            for json_data in nodes:
                yield Node(session=self.session, uri=json_data["Uri"])

            uri = self.payload("Pages.NextPage")

    def __iter__(self) -> Iterator["Node"]:
        return self.iter_children()


class Smug:
    def __init__(
        self,
        session: rauth.OAuth1Session | None = None,
        access: str = "Public",
        permissions: str = "Read",
    ) -> None:
        self._injected_session = session
        assert access in {"Public", "Full"}
        assert permissions in {"Read", "Add", "Modify"}
        self.access = access
        self.permissions = permissions

    @functools.cached_property
    def session(self) -> rauth.OAuth1Session:
        if self._injected_session is not None:
            return self._injected_session
        return get_session(access=self.access, permissions=self.permissions)

    @functools.cached_property
    def root(self) -> Node:
        url, params = build_url_and_params("/api/v2!authuser")
        resp = self.session.get(url, params=params)
        resp.raise_for_status()

        auth_user_data = resp.json()
        root_uri = get_value(auth_user_data, "Response.User.Uris.Node.Uri")
        return Node(session=self.session, uri=root_uri)
