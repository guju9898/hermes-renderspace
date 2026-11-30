"""Tool handlers for the Renderspace plugin — what runs when a tool is called.

Every handler receives the model's arguments as a dict, always returns a JSON
string (success and errors alike), and never raises.

The Renderspace API key is read only through Hermes's secret scope
(``agent.secret_scope.get_secret``), honouring the active profile. This module
never reads ``os.environ`` for the key, never opens ``.env``/``auth.json`` or
any other credential file, and never logs the key.
"""

import json
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://www.renderspace.ai/api/v1"
API_KEY_ENV = "RENDERSPACE_API_KEY"
USER_AGENT = "hermes-renderspace/1.0.0"

_CREATE_TIMEOUT = 180  # POST /renders is synchronous; renders take a while.
_READ_TIMEOUT = 30

_SPACE_TYPES = ("landscape", "exterior", "interior")

_MISSING_KEY_ERROR = (
    "No Renderspace API key is configured. Add RENDERSPACE_API_KEY through "
    "Hermes (you are prompted for it when installing this plugin, or run "
    "`hermes plugins config renderspace`). Keys are created in the "
    "Renderspace web app under Profile -> API Keys on a Professional or "
    "Business plan."
)


def _api_key():
    """Return the configured Renderspace API key via Hermes secrets, or ''."""
    try:
        from agent.secret_scope import get_secret

        return (get_secret(API_KEY_ENV) or "").strip()
    except Exception:
        return ""


def check_requirements() -> bool:
    """Availability check: the tools are offered only when a key is set."""
    return bool(_api_key())


def _open(request, timeout):
    """Open a credentialed request the way Hermes's own provider calls do.

    ``open_credentialed_url`` drops credential headers when a redirect leaves
    the original origin. Outside Hermes (local testing) it falls back to
    plain ``urllib``.
    """
    try:
        from hermes_cli.urllib_security import open_credentialed_url
    except Exception:
        return urllib.request.urlopen(request, timeout=timeout)
    return open_credentialed_url(request, timeout=timeout)


def _request(method, path, body=None, timeout=_READ_TIMEOUT):
    """Call the Renderspace API. Returns the parsed payload dict.

    On any failure returns ``{"error": ...}`` (with ``status``/``code`` when
    the API provided them) instead of raising.
    """
    key = _api_key()
    if not key:
        return {"error": _MISSING_KEY_ERROR}

    data = None
    headers = {
        "Authorization": f"Bearer {key}",
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(
        API_BASE + path, data=data, headers=headers, method=method
    )
    try:
        with _open(request, timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return _http_error(exc)
    except Exception as exc:  # URLError, timeouts, TLS, ...
        return {"error": f"Renderspace API request failed: {exc}"}

    try:
        payload = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        return {"error": "Renderspace API returned a non-JSON response."}
    return payload if isinstance(payload, dict) else {"data": payload}


def _http_error(exc):
    """Translate an HTTPError into the handler error shape."""
    result = {"error": f"Renderspace API returned HTTP {exc.code}.", "status": exc.code}
    try:
        raw = exc.read().decode("utf-8", errors="replace")
        payload = json.loads(raw) if raw else {}
    except Exception:
        payload = {}
    if isinstance(payload, dict):
        detail = payload.get("error")
        if isinstance(detail, dict):
            if detail.get("message"):
                result["error"] = detail["message"]
            if detail.get("code"):
                result["code"] = detail["code"]
        elif isinstance(detail, str) and detail:
            result["error"] = detail
    if exc.code == 401:
        result["error"] = (
            "Renderspace API key was rejected (401). Check that "
            "RENDERSPACE_API_KEY is a valid rs_live_ key from a Professional "
            "or Business account."
        )
    elif exc.code == 402:
        result["error"] = (
            "Out of Renderspace credits or the subscription is inactive "
            "(402). Each successful render costs 2 credits."
        )
    elif exc.code == 429:
        result["error"] = "Renderspace API rate limit reached (429) — 60 requests/minute per key."
        retry_after = exc.headers.get("Retry-After") if exc.headers else None
        if retry_after:
            result["retry_after"] = retry_after
    return result


def _error(message):
    return json.dumps({"error": message})


def create_render(args: dict, **kwargs) -> str:
    """POST /renders — create a render (2 credits on success)."""
    del kwargs
    space_type = (args.get("space_type") or "").strip()
    image_url = (args.get("image_url") or "").strip()
    if space_type not in _SPACE_TYPES:
        return _error("space_type must be one of: landscape, exterior, interior.")
    if not image_url.startswith(("https://", "http://")):
        return _error("image_url must be a publicly reachable http(s) URL of the job-site photo.")

    body = {"space_type": space_type, "image_url": image_url}
    instruction = args.get("instruction")
    if isinstance(instruction, str) and instruction.strip():
        body["instruction"] = instruction.strip()
    options = args.get("options")
    if isinstance(options, dict) and options:
        body["options"] = options
    prompt = args.get("prompt")
    if isinstance(prompt, str) and prompt.strip():
        body["prompt"] = prompt.strip()
    realism = args.get("realism")
    if realism is not None:
        try:
            realism_value = float(realism)
        except (TypeError, ValueError):
            return _error("realism must be a number between 0 and 100.")
        if not 0 <= realism_value <= 100:
            return _error("realism must be a number between 0 and 100.")
        body["realism"] = realism_value
    idempotency_key = args.get("idempotency_key")
    if isinstance(idempotency_key, str) and idempotency_key.strip():
        body["idempotency_key"] = idempotency_key.strip()

    return json.dumps(_request("POST", "/renders", body=body, timeout=_CREATE_TIMEOUT))


def get_render(args: dict, **kwargs) -> str:
    """GET /renders/{id} — fetch one render."""
    del kwargs
    render_id = (args.get("id") or "").strip()
    if not render_id:
        return _error("id is required — the render ID returned by renderspace_create_render.")
    path = "/renders/" + urllib.parse.quote(render_id, safe="")
    return json.dumps(_request("GET", path))


def list_renders(args: dict, **kwargs) -> str:
    """GET /renders — list recent renders."""
    del kwargs
    limit = args.get("limit", 20)
    try:
        limit_value = int(limit)
    except (TypeError, ValueError):
        return _error("limit must be an integer between 1 and 100.")
    if not 1 <= limit_value <= 100:
        return _error("limit must be an integer between 1 and 100.")
    return json.dumps(_request("GET", f"/renders?limit={limit_value}"))


def get_credits(args: dict, **kwargs) -> str:
    """GET /credits — plan and credit balance. Does not consume credits."""
    del args, kwargs
    return json.dumps(_request("GET", "/credits"))
