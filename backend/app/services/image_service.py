"""NanoBanana / OpenAI-images-compatible and Gemini generateContent image APIs."""

from __future__ import annotations

import base64
import logging
import math
import time
from urllib.parse import urlencode, urlparse

import httpx

from app.config import get_settings
from app.core.exceptions import ExternalAPIException

logger = logging.getLogger(__name__)


class ImageService:
    """Image generation via OpenAI-compatible ``/v1/images/generations`` or
    Gemini REST ``/v1beta/models/{model}:generateContent``.
    """

    RESOLUTION_MAP: dict[str, dict[str, int]] = {
        "1K": {"width": 1024, "height": 1024},
        "2K": {"width": 2048, "height": 2048},
        "4K": {"width": 4096, "height": 4096},
    }

    ASPECT_RATIO_MAP: dict[str, tuple[int, int]] = {
        "1:1": (1, 1),
        "16:9": (16, 9),
        "9:16": (9, 16),
        "4:3": (4, 3),
        "3:4": (3, 4),
        "3:2": (3, 2),
        "2:3": (2, 3),
        "21:9": (21, 9),
        "9:21": (9, 21),
        "1:2": (1, 2),
    }

    TIMEOUT_MAP: dict[str, int] = {
        "1K": 360,
        "2K": 600,
        "4K": 1200,
    }

    @staticmethod
    def resolve_generations_url(api_base: str) -> str:
        """OpenAI-style image generations URL."""
        base = (api_base or "").strip().rstrip("/")
        if not base:
            base = "https://api.keepgo.icu"
        if base.endswith("/v1"):
            return f"{base}/images/generations"
        return f"{base}/v1/images/generations"

    @staticmethod
    def resolve_gemini_generate_content_url(api_base: str, model_id: str) -> str:
        """Gemini REST: ``POST {base}/v1beta/models/{model}:generateContent``."""
        base = (api_base or "").strip().rstrip("/")
        if not base:
            base = "https://api.keepgo.icu"
        if base.endswith("/v1"):
            base = base[:-3].rstrip("/")
        mid = model_id.strip()
        if mid.startswith("models/"):
            mid = mid[len("models/") :]
        return f"{base}/v1beta/models/{mid}:generateContent"

    def __init__(self, api_key: str | None = None, api_base_url: str | None = None) -> None:
        settings = get_settings()
        self.api_key = api_key or settings.NANOBANANA_API_KEY
        self.api_base = (api_base_url or settings.NANOBANANA_API_BASE).rstrip("/")
        self.model = settings.NANOBANANA_MODEL
        self._http_trust_env = settings.NANOBANANA_HTTP_TRUST_ENV
        self._api_style = settings.NANOBANANA_API_STYLE.strip().lower()
        self.generations_url = self.resolve_generations_url(self.api_base)
        self.gemini_content_url = self.resolve_gemini_generate_content_url(
            self.api_base, self.model
        )
        self._gemini_key_query = settings.NANOBANANA_GEMINI_KEY_QUERY

        if not self.api_key:
            raise ExternalAPIException(
                "NanoBanana",
                "No API key configured. Provide a BYOK key or set NANOBANANA_API_KEY.",
            )

    @staticmethod
    def build_effective_prompt(
        prompt: str,
        *,
        reference_image_base64: str | None = None,
        edit_instruction: str | None = None,
    ) -> str:
        """User-visible / stored prompt text (OpenAI ``prompt`` field or Gemini text part)."""
        if reference_image_base64 is not None:
            combined = prompt
            if edit_instruction:
                combined = (
                    f"{edit_instruction}\n\nOriginal prompt context: {prompt}"
                )
            return combined
        return prompt

    def generate_image(
        self,
        prompt: str,
        resolution: str = "2K",
        aspect_ratio: str = "16:9",
        reference_image_base64: str | None = None,
        edit_instruction: str | None = None,
    ) -> dict:
        width, height = self._calculate_dimensions(resolution, aspect_ratio)
        timeout = self.TIMEOUT_MAP.get(resolution, 600)

        if self._api_style == "gemini_generate_content":
            return self._generate_via_gemini_content(
                prompt=prompt,
                width=width,
                height=height,
                aspect_ratio=aspect_ratio,
                resolution=resolution,
                timeout=float(timeout),
                reference_image_base64=reference_image_base64,
                edit_instruction=edit_instruction,
            )

        return self._generate_via_openai_images(
            prompt=prompt,
            width=width,
            height=height,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            timeout=float(timeout),
            reference_image_base64=reference_image_base64,
            edit_instruction=edit_instruction,
        )

    def _generate_via_openai_images(
        self,
        *,
        prompt: str,
        width: int,
        height: int,
        aspect_ratio: str,
        resolution: str,
        timeout: float,
        reference_image_base64: str | None,
        edit_instruction: str | None,
    ) -> dict:
        size_str = f"{width}x{height}"
        body: dict = {
            "model": self.model,
            "n": 1,
            "size": size_str,
            "aspect_ratio": aspect_ratio,
            "response_format": "b64_json",
        }

        effective = self.build_effective_prompt(
            prompt,
            reference_image_base64=reference_image_base64,
            edit_instruction=edit_instruction,
        )
        body["prompt"] = effective
        if reference_image_base64 is not None:
            body["image"] = reference_image_base64

        endpoint = self.generations_url
        host = urlparse(endpoint).netloc or self.api_base
        start_time = time.monotonic()

        try:
            with httpx.Client(
                timeout=timeout,
                trust_env=self._http_trust_env,
            ) as client:
                response = client.post(
                    endpoint,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json=body,
                )
                response.raise_for_status()
                try:
                    result = response.json()
                except ValueError:
                    snippet = (response.text or "")[:400]
                    raise ExternalAPIException(
                        "NanoBanana",
                        f"Response is not JSON (HTTP {response.status_code}). "
                        f"Check NANOBANANA_API_BASE (resolved URL: {endpoint}). Body preview: {snippet!r}",
                    ) from None
        except httpx.TimeoutException as exc:
            duration_ms = int((time.monotonic() - start_time) * 1000)
            logger.error(
                "NanoBanana API timeout after %d ms (resolution=%s): %s",
                duration_ms,
                resolution,
                exc,
            )
            raise ExternalAPIException(
                "NanoBanana",
                f"Image generation timed out after {duration_ms}ms "
                f"(resolution={resolution})",
            ) from exc
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            detail = exc.response.text[:500]
            logger.error("NanoBanana API HTTP %d: %s", status, detail)
            raise ExternalAPIException(
                "NanoBanana", f"HTTP {status}: {detail}"
            ) from exc
        except httpx.RequestError as exc:
            logger.error(
                "NanoBanana connection failed host=%s url=%s: %s",
                host,
                endpoint,
                exc,
            )
            raise ExternalAPIException(
                "NanoBanana",
                f"Cannot reach API ({host}): {exc}. "
                f"Check NANOBANANA_API_BASE, VPN/DNS, firewall, and that the resolved URL is correct: {endpoint}",
            ) from exc

        duration_ms = int((time.monotonic() - start_time) * 1000)

        data_list = result.get("data", [])
        if not data_list:
            raise ExternalAPIException(
                "NanoBanana", "No image data returned in response"
            )

        image_data = data_list[0]
        image_base64 = image_data.get("b64_json", "")
        if not image_base64:
            raise ExternalAPIException(
                "NanoBanana", "Empty base64 image data in response"
            )

        logger.info(
            "NanoBanana OpenAI-image %d ms: %dx%d (%s, %s)",
            duration_ms,
            width,
            height,
            resolution,
            aspect_ratio,
        )

        return {
            "image_base64": image_base64,
            "width": width,
            "height": height,
            "duration_ms": duration_ms,
        }

    def _generate_via_gemini_content(
        self,
        *,
        prompt: str,
        width: int,
        height: int,
        aspect_ratio: str,
        resolution: str,
        timeout: float,
        reference_image_base64: str | None,
        edit_instruction: str | None,
    ) -> dict:
        effective = self.build_effective_prompt(
            prompt,
            reference_image_base64=reference_image_base64,
            edit_instruction=edit_instruction,
        )

        parts: list[dict] = []
        if reference_image_base64 is not None:
            parts.append(
                {
                    "inlineData": {
                        "mimeType": "image/png",
                        "data": reference_image_base64,
                    }
                }
            )
        parts.append({"text": effective})

        body: dict = {
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": {
                "responseModalities": ["TEXT", "IMAGE"],
                "imageConfig": {"aspectRatio": aspect_ratio},
            },
        }

        endpoint = self.gemini_content_url
        if self._gemini_key_query:
            endpoint = f"{endpoint}?{urlencode({'key': self.api_key})}"
        host = urlparse(endpoint.split("?")[0]).netloc or self.api_base
        start_time = time.monotonic()

        headers = {
            "Content-Type": "application/json",
        }
        if not self._gemini_key_query:
            headers["Authorization"] = f"Bearer {self.api_key}"

        try:
            with httpx.Client(
                timeout=timeout,
                trust_env=self._http_trust_env,
            ) as client:
                response = client.post(endpoint, headers=headers, json=body)
                response.raise_for_status()
                try:
                    result = response.json()
                except ValueError:
                    snippet = (response.text or "")[:400]
                    raise ExternalAPIException(
                        "NanoBanana",
                        f"Response is not JSON (HTTP {response.status_code}). "
                        f"Gemini URL: {self.gemini_content_url}. Body preview: {snippet!r}",
                    ) from None
        except httpx.TimeoutException as exc:
            duration_ms = int((time.monotonic() - start_time) * 1000)
            raise ExternalAPIException(
                "NanoBanana",
                f"Gemini generateContent timed out after {duration_ms}ms "
                f"(resolution={resolution})",
            ) from exc
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            detail = exc.response.text[:500]
            logger.error("NanoBanana Gemini HTTP %d: %s", status, detail)
            raise ExternalAPIException(
                "NanoBanana", f"HTTP {status}: {detail}"
            ) from exc
        except httpx.RequestError as exc:
            logger.error(
                "NanoBanana Gemini connection host=%s url=%s: %s",
                host,
                self.gemini_content_url,
                exc,
            )
            raise ExternalAPIException(
                "NanoBanana",
                f"Cannot reach Gemini API ({host}): {exc}. "
                f"Resolved: {self.gemini_content_url}",
            ) from exc

        duration_ms = int((time.monotonic() - start_time) * 1000)

        image_base64 = self._extract_gemini_inline_image_b64(result)
        if not image_base64:
            preview = str(result)[:600]
            raise ExternalAPIException(
                "NanoBanana",
                "Gemini response had no inline image data. "
                f"Check model / responseModalities. Snippet: {preview!r}",
            )

        logger.info(
            "NanoBanana Gemini generateContent %d ms: %dx%d (%s, %s)",
            duration_ms,
            width,
            height,
            resolution,
            aspect_ratio,
        )

        return {
            "image_base64": image_base64,
            "width": width,
            "height": height,
            "duration_ms": duration_ms,
        }

    @staticmethod
    def _extract_gemini_inline_image_b64(payload: dict) -> str:
        """Pull first image ``inlineData.data`` from generateContent JSON."""
        candidates = payload.get("candidates") or []
        for cand in candidates:
            content = cand.get("content") or {}
            parts = content.get("parts") or []
            for part in parts:
                if not isinstance(part, dict):
                    continue
                inline = part.get("inlineData") or part.get("inline_data")
                if isinstance(inline, dict):
                    data = inline.get("data")
                    if isinstance(data, str) and data.strip():
                        return data.strip()
        return ""

    def _calculate_dimensions(
        self, resolution: str, aspect_ratio: str
    ) -> tuple[int, int]:
        base = self.RESOLUTION_MAP.get(resolution)
        if base is None:
            base = self.RESOLUTION_MAP["2K"]

        ratio = self.ASPECT_RATIO_MAP.get(aspect_ratio)
        if ratio is None:
            ratio = (16, 9)

        rw, rh = ratio
        area = base["width"] * base["height"]

        height = math.sqrt(area * rh / rw)
        width = height * rw / rh

        width = max(8, round(width / 8) * 8)
        height = max(8, round(height / 8) * 8)

        return int(width), int(height)

    @staticmethod
    def image_bytes_from_base64(b64_string: str) -> bytes:
        return base64.b64decode(b64_string)

    @staticmethod
    def image_size_bytes(b64_string: str) -> int:
        padding = b64_string.count("=")
        return (len(b64_string) * 3) // 4 - padding
