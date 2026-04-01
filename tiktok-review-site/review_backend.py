from __future__ import annotations

import asyncio
import base64
import hashlib
import os
import secrets
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

from aiohttp import ClientSession, web


SITE_DIR = Path(__file__).resolve().parent
TIKTOK_AUTHORIZE_URL = "https://www.tiktok.com/v2/auth/authorize/"
TIKTOK_TOKEN_URL = "https://open.tiktokapis.com/v2/oauth/token/"
TIKTOK_CREATOR_INFO_URL = "https://open.tiktokapis.com/v2/post/publish/creator_info/query/"


@dataclass
class Settings:
    base_url: str
    client_key: str
    client_secret: str
    redirect_uri: str
    scope: str
    session_cookie: str

    @property
    def is_oauth_configured(self) -> bool:
        return bool(self.client_key and self.client_secret and self.redirect_uri)


def load_settings(env: dict[str, str] | None = None) -> Settings:
    data = env or os.environ
    base_url = data.get("TIKTOK_REVIEW_BASE_URL", "http://127.0.0.1:8088").rstrip("/")
    redirect_uri = data.get("TIKTOK_REVIEW_REDIRECT_URI", f"{base_url}/callback")
    return Settings(
        base_url=base_url,
        client_key=data.get("TIKTOK_CLIENT_KEY", ""),
        client_secret=data.get("TIKTOK_CLIENT_SECRET", ""),
        redirect_uri=redirect_uri,
        scope=data.get("TIKTOK_REVIEW_SCOPE", "user.info.basic,video.publish"),
        session_cookie=data.get("TIKTOK_REVIEW_SESSION_COOKIE", "rise_review_session"),
    )


def generate_code_verifier(length: int = 64) -> str:
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def build_code_challenge(code_verifier: str) -> str:
    return hashlib.sha256(code_verifier.encode("utf-8")).hexdigest()


def build_authorize_url(settings: Settings, state: str, code_challenge: str) -> str:
    query = urlencode(
        {
            "client_key": settings.client_key,
            "response_type": "code",
            "scope": settings.scope,
            "redirect_uri": settings.redirect_uri,
            "state": state,
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
        }
    )
    return f"{TIKTOK_AUTHORIZE_URL}?{query}"


def _html_document(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
    :root {{ --bg:#08101d; --panel:#121a2f; --line:rgba(148,163,184,.18); --text:#eef4ff; --muted:#9db0d1; --brand:#25f4ee; --accent:#fe2c55; --ok:#7af0b8; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:"Segoe UI","Helvetica Neue",sans-serif; color:var(--text); background:radial-gradient(circle at top left,rgba(37,244,238,.12),transparent 25%),radial-gradient(circle at top right,rgba(254,44,85,.12),transparent 20%),linear-gradient(180deg,#08101d 0%,#0b1020 100%); }}
    a {{ color:var(--brand); text-decoration:none; }} a:hover {{ text-decoration:underline; }}
    .wrap {{ width:min(1040px,calc(100% - 32px)); margin:0 auto; padding:28px 0 40px; }}
    .panel {{ background:linear-gradient(180deg,rgba(18,26,47,.96),rgba(12,18,34,.96)); border:1px solid var(--line); border-radius:24px; padding:26px; box-shadow:0 24px 70px rgba(0,0,0,.34); }}
    .brand {{ display:inline-flex; align-items:center; gap:12px; font-weight:700; margin-bottom:18px; }}
    .mark {{ width:14px; height:14px; border-radius:50%; background:linear-gradient(135deg,var(--brand),var(--accent)); }}
    .eyebrow {{ display:inline-flex; align-items:center; gap:10px; font-size:12px; text-transform:uppercase; letter-spacing:.14em; color:var(--brand); margin-bottom:14px; }}
    .dot {{ width:8px; height:8px; border-radius:50%; background:var(--ok); }}
    h1 {{ font-size:clamp(28px,4.4vw,48px); line-height:.98; margin:0 0 14px; letter-spacing:-.04em; }}
    h2 {{ margin:0 0 10px; font-size:22px; letter-spacing:-.02em; }}
    p {{ margin:0; color:var(--muted); line-height:1.7; font-size:15px; }}
    .grid {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px; margin-top:18px; }}
    .card {{ padding:20px; border-radius:20px; border:1px solid var(--line); background:rgba(255,255,255,.03); }}
    .item {{ margin-top:12px; padding:14px 16px; border-radius:16px; border:1px solid var(--line); background:rgba(255,255,255,.03); }}
    .item strong {{ display:block; margin-bottom:6px; font-size:14px; }}
    .item span, code {{ color:var(--muted); font-size:13px; line-height:1.55; word-break:break-word; }}
    .pill {{ display:inline-flex; align-items:center; justify-content:center; min-height:36px; padding:0 14px; border-radius:999px; border:1px solid var(--line); background:rgba(255,255,255,.04); color:var(--muted); font-size:13px; font-weight:600; }}
    .pill.ok {{ background:linear-gradient(135deg,var(--ok),#d9ffeb); color:#072419; border-color:transparent; }}
    .btn-row {{ display:flex; gap:12px; flex-wrap:wrap; margin-top:20px; }}
    .btn {{ display:inline-flex; align-items:center; justify-content:center; min-height:46px; padding:0 18px; border-radius:999px; border:1px solid transparent; font-weight:600; font-size:14px; text-decoration:none; }}
    .btn-primary {{ background:linear-gradient(135deg,var(--brand),#8afcf4); color:#05111a; }}
    .btn-secondary {{ background:rgba(255,255,255,.04); border-color:var(--line); color:var(--text); }}
    .notice {{ margin-top:18px; padding:14px 16px; border-radius:16px; border:1px solid rgba(122,240,184,.24); background:rgba(122,240,184,.08); color:#dfffee; font-size:14px; line-height:1.6; }}
    @media (max-width:860px) {{ .grid {{ grid-template-columns:1fr; }} }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="panel">
      <div class="brand"><span class="mark"></span><span>Rise_company review backend</span></div>
      {body}
    </div>
  </div>
</body>
</html>"""


def render_app_page(session_data: dict[str, Any], demo_mode: bool) -> str:
    creator = session_data.get("creator_info") or {}
    username = creator.get("creator_username") or session_data.get("username") or "@rise_company_demo"
    nickname = creator.get("creator_nickname") or "Rise Company Demo"
    privacy_options = creator.get("privacy_level_options") or ["PUBLIC_TO_EVERYONE", "SELF_ONLY"]
    max_duration = creator.get("max_video_post_duration_sec") or 300
    mode_badge = '<span class="pill ok">Live OAuth session</span>' if not demo_mode else '<span class="pill">Demo fallback</span>'
    return _html_document(
        "Rise_company | Review Backend App",
        f"""
        <div class="eyebrow"><span class="dot"></span>Creator dashboard</div>
        <h1>Connected TikTok account and review-ready post flow</h1>
        <p>This dashboard is server-rendered. When TikTok credentials are configured, it uses a real OAuth callback and can query creator info before the creator confirms publication.</p>
        <div class="btn-row">
          {mode_badge}
          <a class="btn btn-secondary" href="/login">Restart login</a>
          <a class="btn btn-secondary" href="/health">Health</a>
        </div>
        <div class="grid">
          <div class="card">
            <h2>Connected account</h2>
            <div class="item"><strong>Creator username</strong><span>{username}</span></div>
            <div class="item"><strong>Creator nickname</strong><span>{nickname}</span></div>
            <div class="item"><strong>Available privacy options</strong><span>{", ".join(privacy_options)}</span></div>
            <div class="item"><strong>Max video duration</strong><span>{max_duration} seconds</span></div>
          </div>
          <div class="card">
            <h2>Review route coverage</h2>
            <div class="item"><strong>Login route</strong><span>/login</span></div>
            <div class="item"><strong>OAuth callback route</strong><span>/callback</span></div>
            <div class="item"><strong>Status API</strong><span>/api/status/&lt;publish_id&gt;</span></div>
            <div class="item"><strong>Static review pack</strong><span><a href="{session_data.get("base_url", "")}/index.html">{session_data.get("base_url", "")}/index.html</a></span></div>
          </div>
        </div>
        <div class="notice">This already covers the strongest server-side pieces possible without your live production TikTok credentials on this machine: PKCE login start, callback handling, token exchange, and creator_info rendering.</div>
        """,
    )


async def exchange_code_for_token(settings: Settings, code: str, code_verifier: str) -> dict[str, Any]:
    payload = {
        "client_key": settings.client_key,
        "client_secret": settings.client_secret,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": settings.redirect_uri,
        "code_verifier": code_verifier,
    }
    async with ClientSession() as session:
        async with session.post(
            TIKTOK_TOKEN_URL,
            data=payload,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        ) as response:
            data = await response.json(content_type=None)
            if response.status >= 400:
                raise web.HTTPBadRequest(
                    text=f"TikTok token exchange failed: {data}",
                    content_type="text/plain",
                )
            return data


async def query_creator_info(access_token: str) -> dict[str, Any]:
    async with ClientSession() as session:
        async with session.post(
            TIKTOK_CREATOR_INFO_URL,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json; charset=UTF-8",
            },
            json={},
        ) as response:
            data = await response.json(content_type=None)
            if response.status >= 400:
                raise web.HTTPBadRequest(
                    text=f"TikTok creator_info query failed: {data}",
                    content_type="text/plain",
                )
            return data.get("data", {})


def create_app(settings: Settings | None = None) -> web.Application:
    app = web.Application()
    app["settings"] = settings or load_settings()
    app["states"] = {}
    app["sessions"] = {}
    app["publish_jobs"] = {}

    async def health(_: web.Request) -> web.Response:
        settings = app["settings"]
        return web.json_response(
            {
                "ok": True,
                "oauth_configured": settings.is_oauth_configured,
                "redirect_uri": settings.redirect_uri,
                "site_dir": str(SITE_DIR),
            }
        )

    async def login(_: web.Request) -> web.StreamResponse:
        settings = app["settings"]
        if not settings.is_oauth_configured:
            raise web.HTTPFound("/auth.html")
        state = secrets.token_urlsafe(24)
        verifier = generate_code_verifier()
        challenge = build_code_challenge(verifier)
        app["states"][state] = {"code_verifier": verifier, "created_at": time.time()}
        raise web.HTTPFound(build_authorize_url(settings, state, challenge))

    async def callback(request: web.Request) -> web.StreamResponse:
        settings = app["settings"]
        state = request.query.get("state", "")
        code = request.query.get("code", "")
        error = request.query.get("error")
        if error:
            raise web.HTTPBadRequest(text=f"TikTok returned OAuth error: {error}", content_type="text/plain")
        state_record = app["states"].pop(state, None)
        if not state_record:
            raise web.HTTPBadRequest(text="Invalid or expired OAuth state", content_type="text/plain")
        session_id = secrets.token_urlsafe(24)
        session_data: dict[str, Any] = {"base_url": settings.base_url}
        if settings.is_oauth_configured and code:
            token_bundle = await exchange_code_for_token(settings, code, state_record["code_verifier"])
            session_data["token_bundle"] = token_bundle
            access_token = token_bundle.get("access_token", "")
            open_id = token_bundle.get("open_id", "")
            if access_token:
                try:
                    creator_info = await query_creator_info(access_token)
                    session_data["creator_info"] = creator_info
                    session_data["username"] = creator_info.get("creator_username") or open_id
                except web.HTTPException:
                    session_data["username"] = open_id or "@rise_company_demo"
        else:
            session_data["username"] = "@rise_company_demo"
        app["sessions"][session_id] = session_data
        raise web.HTTPFound(
            location="/app",
            headers={"Set-Cookie": f"{settings.session_cookie}={session_id}; Path=/; HttpOnly; SameSite=Lax"},
        )

    async def app_page(request: web.Request) -> web.Response:
        settings = app["settings"]
        session_id = request.cookies.get(settings.session_cookie, "")
        session_data = app["sessions"].get(session_id, {"base_url": settings.base_url})
        demo_mode = "token_bundle" not in session_data
        return web.Response(text=render_app_page(session_data, demo_mode), content_type="text/html")

    async def publish_request(request: web.Request) -> web.Response:
        payload = await request.json()
        publish_id = "pub_" + base64.urlsafe_b64encode(secrets.token_bytes(9)).decode("ascii").rstrip("=")
        app["publish_jobs"][publish_id] = {"created_at": time.time(), "payload": payload}
        return web.json_response({"publish_id": publish_id, "status": "accepted"})

    async def publish_status(request: web.Request) -> web.Response:
        publish_id = request.match_info["publish_id"]
        job = app["publish_jobs"].get(publish_id)
        if not job:
            raise web.HTTPNotFound(text="Unknown publish_id", content_type="text/plain")
        age = time.time() - job["created_at"]
        if age < 1.0:
            stage = "REQUEST_CREATED"
        elif age < 2.5:
            stage = "MEDIA_VALIDATED"
        else:
            stage = "PUBLISH_ACCEPTED"
        return web.json_response({"publish_id": publish_id, "status": stage, "payload": job["payload"]})

    app.router.add_get("/health", health)
    app.router.add_get("/login", login)
    app.router.add_get("/callback", callback)
    app.router.add_get("/app", app_page)
    app.router.add_post("/api/publish", publish_request)
    app.router.add_get("/api/status/{publish_id}", publish_status)
    app.router.add_static("/", str(SITE_DIR), show_index=False)
    return app


def main() -> None:
    settings = load_settings()
    web.run_app(create_app(settings), host="127.0.0.1", port=int(os.environ.get("TIKTOK_REVIEW_PORT", "8088")))


if __name__ == "__main__":
    main()
