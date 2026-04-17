"""Health check endpoints."""

import httpx
from fastapi import APIRouter

from app.config import get_settings
from app.services.image_service import ImageService

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/nanobanana")
async def nanobanana_connectivity() -> dict:
    """Help debug NanoBanana: resolved URL(s) and a quick POST probe (empty body, no key)."""
    settings = get_settings()
    style = settings.NANOBANANA_API_STYLE.strip().lower()
    openai_url = ImageService.resolve_generations_url(settings.NANOBANANA_API_BASE)
    gemini_url = ImageService.resolve_gemini_generate_content_url(
        settings.NANOBANANA_API_BASE,
        settings.NANOBANANA_MODEL,
    )
    out: dict = {
        "api_key_configured": bool(settings.NANOBANANA_API_KEY.strip()),
        "nanobanana_api_base_raw": settings.NANOBANANA_API_BASE,
        "nanobanana_api_style": style,
        "nanobanana_model": settings.NANOBANANA_MODEL,
        "resolved_openai_images_url": openai_url,
        "resolved_gemini_generate_content_url": gemini_url,
        "active_probe_url": gemini_url if style == "gemini_generate_content" else openai_url,
        "config_from_env": (
            "backend/app/config.py 从仓库根目录 .env 与 backend/.env 加载，"
            "后者覆盖前者；修改后需重启 uvicorn。"
        ),
        "probe": None,
    }
    probe_url = out["active_probe_url"]
    try:
        async with httpx.AsyncClient(
            timeout=8.0,
            follow_redirects=True,
            trust_env=settings.NANOBANANA_HTTP_TRUST_ENV,
        ) as client:
            r = await client.post(probe_url, json={})
            code = r.status_code
            if code in (401, 403):
                hint = (
                    "网络与路径正常：服务端要求鉴权，空请求被拒绝是预期行为。"
                    "若配图仍失败，请核对 NANOBANANA_API_KEY 与网关文档（Bearer / ?key= 等）。"
                )
            elif code == 404:
                hint = (
                    "路径可能不对：OpenAI 风格应为 …/v1/images/generations；"
                    "Gemini 风格应为 …/v1beta/models/{model}:generateContent。"
                )
            elif code >= 500:
                hint = "服务端 5xx，与本地配置无关，可稍后再试或联系网关。"
            else:
                hint = "已收到 HTTP 响应，可继续用「直接生成」试一次完整请求。"
            out["probe"] = {
                "ok": True,
                "status_code": code,
                "detail": hint,
            }
    except httpx.RequestError as exc:
        out["probe"] = {"ok": False, "error": str(exc)[:500]}
    return out
