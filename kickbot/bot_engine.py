"""Per-account Kick.com browser bot using Playwright."""

from __future__ import annotations

import random
import time
from typing import Any, Optional
from urllib.parse import urlparse

from playwright.sync_api import Browser, Playwright, sync_playwright

from state import registry

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
]

INIT_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', {
  get: () => undefined
});
"""

MUTE_PLAY_JS = """
() => {
  document.querySelectorAll('video').forEach(v => {
    try {
      v.muted = true;
      v.play().catch(() => {});
    } catch (e) {}
  });
}
"""


class KickBot:
    def __init__(
        self,
        bot_id: int,
        email: str,
        password: str,
        proxy: Optional[str] = None,
        headless: bool = True,
    ) -> None:
        self.bot_id = bot_id
        self.email = email
        self.password = password
        self.proxy = proxy
        self.headless = headless
        self._stop = False
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[Browser] = None

    def stop(self) -> None:
        self._stop = True
        try:
            if self._browser is not None:
                self._browser.close()
        except Exception:
            pass
        try:
            if self._playwright is not None:
                self._playwright.stop()
        except Exception:
            pass

    def _proxy_config(self) -> Optional[dict[str, Any]]:
        if not self.proxy:
            return None
        raw = self.proxy.strip()
        # Expect http://user:pass@ip:port or http://ip:port
        parsed = urlparse(raw)
        if not parsed.hostname:
            return {"server": raw}
        server = f"{parsed.scheme or 'http'}://{parsed.hostname}"
        if parsed.port:
            server = f"{server}:{parsed.port}"
        cfg: dict[str, Any] = {"server": server}
        if parsed.username:
            cfg["username"] = parsed.username
        if parsed.password:
            cfg["password"] = parsed.password
        return cfg

    def run(self, stream_url: str) -> None:
        errored = False
        try:
            registry.update(
                self.bot_id,
                email=self.email,
                status="starting",
                error="",
                uptime_seconds=0,
            )

            self._playwright = sync_playwright().start()
            launch_kwargs: dict[str, Any] = {
                "headless": self.headless,
                "args": [
                    "--mute-audio",
                    "--disable-blink-features=AutomationControlled",
                ],
            }
            proxy_cfg = self._proxy_config()
            if proxy_cfg:
                launch_kwargs["proxy"] = proxy_cfg

            self._browser = self._playwright.chromium.launch(**launch_kwargs)

            width = random.randint(1280, 1580)
            height = random.randint(800, 1000)
            user_agent = random.choice(USER_AGENTS)

            context = self._browser.new_context(
                user_agent=user_agent,
                viewport={"width": width, "height": height},
                locale="en-US",
            )
            page = context.new_page()
            page.add_init_script(INIT_SCRIPT)

            page.goto(
                "https://kick.com/login",
                wait_until="domcontentloaded",
                timeout=40000,
            )
            page.fill('input[name="email"]', self.email)
            page.fill('input[name="password"]', self.password)
            page.click('button[type="submit"]')
            time.sleep(5)

            if self._stop:
                return

            page.goto(stream_url, wait_until="domcontentloaded", timeout=40000)
            time.sleep(6)
            page.evaluate(MUTE_PLAY_JS)

            started_at = time.time()
            registry.update(
                self.bot_id,
                status="live",
                started_at=started_at,
                uptime_seconds=0,
                error="",
            )

            while not self._stop:
                try:
                    page.evaluate(MUTE_PLAY_JS)
                except Exception:
                    pass
                uptime = int(time.time() - started_at)
                registry.update(self.bot_id, uptime_seconds=uptime, status="live")
                # Sleep in small chunks so stop() is responsive
                for _ in range(30):
                    if self._stop:
                        break
                    time.sleep(1)

        except Exception as exc:
            errored = True
            msg = str(exc)[:120]
            registry.update(self.bot_id, status="error", error=msg)
        finally:
            try:
                if self._browser is not None:
                    self._browser.close()
            except Exception:
                pass
            try:
                if self._playwright is not None:
                    self._playwright.stop()
            except Exception:
                pass
            self._browser = None
            self._playwright = None
            if not errored:
                registry.update(self.bot_id, status="stopped")
