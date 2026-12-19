"""Temporary Douyin extractor compatibility for yt-dlp.

Douyin started requiring a signed web-detail request in late 2026.  The
upstream fix is still under review, so apply the minimum equivalent behavior
only when the installed extractor does not already provide it.
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import uuid
from typing import Any, Optional


_WEBPAGE_HOST = "https://www.douyin.com/"
_DETAIL_API = "https://www.douyin.com/aweme/v1/web/aweme/detail/"
_SEC_SALT = "A96D855A08C0A9707F8BEF0D9A527E4E"
_AID = 6383


def apply_douyin_compat(douyin_cls: Optional[type] = None) -> bool:
    """Patch legacy yt-dlp DouyinIE; return True only when patching occurred."""
    if douyin_cls is None:
        from yt_dlp.extractor.tiktok import DouyinIE

        douyin_cls = DouyinIE

    if hasattr(douyin_cls, "_sign_query"):
        return False

    from yt_dlp.utils import ExtractorError

    def _get_ttwid(self: Any) -> Optional[str]:
        self._request_webpage(
            f"{_WEBPAGE_HOST}ttwid/register",
            None,
            data=json.dumps(
                {"aid": _AID, "service": "www.douyin.com"}
            ).encode(),
            headers={"content-type": "application/json"},
        )
        cookie = self._get_cookies(_WEBPAGE_HOST).get("ttwid")
        return cookie.value if cookie else None

    def _ensure_required_cookies(self: Any) -> None:
        for name in ("passport_csrf_token", "ttwid"):
            if self._get_cookies(_WEBPAGE_HOST).get(name):
                continue
            value = _get_ttwid(self) if name == "ttwid" else uuid.uuid4().hex
            if not value:
                raise ExtractorError("Unable to generate required Douyin cookies")
            self._set_cookie(".douyin.com", name, value)

    def _get_uifid(self: Any) -> str:
        cookies = self._get_cookies(_WEBPAGE_HOST)
        for name in (
            "uifid",
            "uifid_temp",
            "uifidtemp",
            "UIFID",
            "UIFID_TEMP",
            "UIFIDTEMP",
        ):
            cookie = cookies.get(name)
            if cookie and cookie.value:
                return cookie.value
        response = self._request_webpage(_WEBPAGE_HOST, None)
        value = response.headers.get("x-tt-trace-host")
        if not value:
            raise ExtractorError("Unable to obtain Douyin UIFID challenge")
        return value

    def _sign_query(self: Any, query: dict[str, Any]) -> dict[str, Any]:
        uifid = _get_uifid(self)
        timestamp = str(int(time.time()))
        signed_query = {**query, "uifid": uifid, "timestamp": timestamp}
        encoded_query = urllib.parse.urlencode(signed_query)
        signature = hashlib.md5(
            f"{uifid}_{timestamp}_{_SEC_SALT}_{encoded_query}".encode()
        ).hexdigest()
        return {**signed_query, "x-secsdk-web-signature": signature}

    def _get_aweme_detail(self: Any, video_id: str) -> Optional[dict[str, Any]]:
        payload = self._download_json(
            _DETAIL_API,
            video_id,
            "Downloading signed web detail JSON",
            "Failed to download signed web detail JSON",
            query=_sign_query(
                self,
                {"aweme_id": video_id, "aid": _AID},
            ),
            fatal=False,
        )
        if not isinstance(payload, dict):
            return None
        detail = payload.get("aweme_detail")
        return detail if isinstance(detail, dict) else None

    def _real_extract(self: Any, url: str) -> dict[str, Any]:
        video_id = self._match_id(url)
        payload = self._download_json(
            _DETAIL_API,
            video_id,
            "Downloading web detail JSON",
            "Failed to download web detail JSON",
            query={"aweme_id": video_id},
            fatal=False,
        )
        detail = payload.get("aweme_detail") if isinstance(payload, dict) else None
        if not isinstance(detail, dict):
            _ensure_required_cookies(self)
            detail = _get_aweme_detail(self, video_id)
        if not detail:
            raise ExtractorError(
                "Fresh cookies (not necessarily logged in) are needed",
                expected=True,
            )
        result = self._parse_aweme_video_app(detail)
        headers = dict(result.get("http_headers") or {})
        headers["Referer"] = _WEBPAGE_HOST
        return {**result, "http_headers": headers}

    douyin_cls._get_ttwid = _get_ttwid
    douyin_cls._ensure_required_cookies = _ensure_required_cookies
    douyin_cls._get_uifid = _get_uifid
    douyin_cls._sign_query = _sign_query
    douyin_cls._get_aweme_detail = _get_aweme_detail
    douyin_cls._real_extract = _real_extract
    douyin_cls._video_downloader_compat = True
    return True
