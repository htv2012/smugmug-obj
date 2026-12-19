from urllib.parse import parse_qsl, urlsplit, urlunsplit

SMUGMUG_ORIGIN = "https://api.smugmug.com"


def u(uri: str) -> str:
    if uri.startswith(("http://", "https://")):
        return uri
    if not uri.startswith("/"):
        uri = f"/{uri}"
    return f"{SMUGMUG_ORIGIN}{uri}"


def build_url_and_params(uri: str) -> tuple[str, dict]:
    url = u(uri)
    split_result = urlsplit(url)
    params = parse_qsl(split_result.query)
    url = urlunsplit(
        (split_result.scheme, split_result.netloc, split_result.path, "", "")
    )
    return url, dict(params)
