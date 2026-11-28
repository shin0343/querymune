import ipaddress
from typing import Literal, Protocol, TypeVar
from urllib.parse import urlsplit

import httpx2
from pydantic import BaseModel, ConfigDict, ValidationError

T = TypeVar("T", bound=BaseModel)
MODEL = "Qwen2.5-1.5B-Instruct-Q4_K_M@91cad51170dc346986eccefdc2dd33a9da36ead9"


class ProviderError(RuntimeError):
    pass


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    action: Literal["create_draft", "abstain"]
    evidence_id: str
    finance_review: bool


class Recommendation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    rule: Literal["verified_authority_for_supplier_context", "keep_current"]


class Provider(Protocol):
    model: str

    def generate(self, schema: type[T], system: str, content: str) -> tuple[T, dict]: ...


class LocalProvider:
    model = MODEL

    def __init__(self, origin: str, key: str):
        url = urlsplit(origin)
        if (
            url.scheme != "http"
            or not url.hostname
            or url.username
            or url.password
            or url.path not in ("", "/")
            or url.query
            or url.fragment
        ):
            raise ValueError("Set QUERYMUNE_LLM_ORIGIN to a local HTTP origin.")
        try:
            is_loopback = ipaddress.ip_address(url.hostname).is_loopback
        except ValueError:
            is_loopback = False
        if not is_loopback:
            raise ValueError("The model provider must use a loopback IP.")
        if not key:
            raise ValueError("Set QUERYMUNE_LLM_KEY for the local model process.")
        self.origin = origin.rstrip("/")
        self.key = key

    def generate(self, schema: type[T], system: str, content: str) -> tuple[T, dict]:
        payload = {
            "model": "querymune-qwen",
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": content},
            ],
            "temperature": 0,
            "seed": 221,
            "max_tokens": 100,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": schema.__name__,
                    "strict": True,
                    "schema": schema.model_json_schema(),
                },
            },
        }
        try:
            with httpx2.Client(timeout=35, trust_env=False) as client:
                response = client.post(
                    f"{self.origin}/v1/chat/completions",
                    json=payload,
                    headers={"Authorization": f"Bearer {self.key}"},
                )
                response.raise_for_status()
            data = response.json()
            choice = data["choices"][0]
            if data.get("model") != payload["model"] or choice["finish_reason"] != "stop":
                raise ValueError("Unexpected model or incomplete output")
            output = schema.model_validate_json(choice["message"]["content"])
            usage = data.get("usage") or {}
            return output, {
                "model": self.model,
                "response_id": data.get("id"),
                "input_tokens": usage.get("prompt_tokens"),
                "output_tokens": usage.get("completion_tokens"),
                "calls": 1,
            }
        except (httpx2.HTTPError, KeyError, IndexError, TypeError, ValueError, ValidationError):
            raise ProviderError(
                "Local inference did not return a valid structured response."
            ) from None
