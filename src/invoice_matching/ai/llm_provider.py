"""LLM Provider 接口：OpenAI-Compatible Chat Completions，避免绑定单一厂商。"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Protocol

import requests

from ..config import settings
from ..logging_config import get_logger

log = get_logger(__name__)


class LlmError(RuntimeError):
    """LLM 调用或解析失败。"""


@dataclass
class LlmUsage:
    """单次 LLM 调用的用量与延迟（供评测统计，安全默认 0）。"""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_ms: int = 0

    def to_dict(self) -> dict:
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "latency_ms": self.latency_ms,
        }


def merge_usage(a: dict | None, b: dict | None) -> dict | None:
    """合并两次调用用量（重试时累计 token 与延迟）。"""
    if a is None:
        return dict(b) if b else None
    if b is None:
        return dict(a)
    return {
        "prompt_tokens": a.get("prompt_tokens", 0) + b.get("prompt_tokens", 0),
        "completion_tokens": a.get("completion_tokens", 0) + b.get("completion_tokens", 0),
        "latency_ms": a.get("latency_ms", 0) + b.get("latency_ms", 0),
    }


class LlmProvider(Protocol):
    def chat(self, messages: list[dict], temperature: float = 0.0) -> str: ...


def _elapsed_ms(start: float) -> int:
    return int((time.perf_counter() - start) * 1000)


@dataclass
class OpenAiCompatibleProvider:
    base_url: str
    api_key: str
    model: str
    timeout: int = 60
    last_usage: LlmUsage | None = field(default=None, init=False, repr=False)

    def chat(self, messages: list[dict], temperature: float = 0.0) -> str:
        url = self.base_url.rstrip("/") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }
        start = time.perf_counter()
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
        except requests.RequestException as exc:
            self.last_usage = LlmUsage(latency_ms=_elapsed_ms(start))
            raise LlmError(f"LLM 请求失败：{exc}") from exc
        elapsed_ms = _elapsed_ms(start)
        if resp.status_code != 200:
            self.last_usage = LlmUsage(latency_ms=elapsed_ms)
            raise LlmError(f"LLM 返回 {resp.status_code}：{resp.text[:200]}")
        try:
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            self.last_usage = LlmUsage(latency_ms=elapsed_ms)
            raise LlmError(f"LLM 响应格式异常：{exc}") from exc
        usage = data.get("usage") or {}
        self.last_usage = LlmUsage(
            prompt_tokens=int(usage.get("prompt_tokens") or 0),
            completion_tokens=int(usage.get("completion_tokens") or 0),
            latency_ms=elapsed_ms,
        )
        return content


def build_provider() -> OpenAiCompatibleProvider | None:
    """根据配置构建 Provider；未配置时返回 None（进入离线模式）。"""
    if not settings.llm_configured:
        return None
    return OpenAiCompatibleProvider(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        model=settings.llm_model,
        timeout=settings.llm_timeout,
    )
