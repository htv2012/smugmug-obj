from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

SMUGMUG_ORIGIN = "https://api.smugmug.com"


def add_auth_params(auth_url, access=None, permissions=None):
    if access is None and permissions is None:
        return auth_url
    split_result = urlsplit(auth_url)
    query = parse_qsl(split_result.query, True)
    if access is not None:
        query = [(k, v) for k, v in query if k != "Access"]
        query.append(("Access", access))
    if permissions is not None:
        query = [(k, v) for k, v in query if k != "Permissions"]
        query.append(("Permissions", permissions))
    return urlunsplit(
        (
            split_result.scheme,
            split_result.netloc,
            split_result.path,
            urlencode(query, True),
            split_result.fragment,
        )
    )


def build_url(uri: str) -> str:
    if uri.startswith(("http://", "https://")):
        return uri
    if not uri.startswith("/"):
        uri = f"/{uri}"
    return f"{SMUGMUG_ORIGIN}{uri}"


def build_url_and_params(uri: str) -> tuple[str, dict]:
    url = build_url(uri)
    split_result = urlsplit(url)
    params = parse_qsl(split_result.query)
    url = urlunsplit(
        (split_result.scheme, split_result.netloc, split_result.path, "", "")
    )
    return url, dict(params)
