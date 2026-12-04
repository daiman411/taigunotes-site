import sys, asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for slug in sys.argv[1:]:
            for w,tag in ((1280,"d"),(390,"m")):
                pg = await b.new_page(viewport={"width":w,"height":900})
                await pg.goto(f"http://localhost:8765/{slug}", wait_until="load")
                await pg.wait_for_timeout(600)
                name = slug.strip("/").replace("/","_") or "home"
                await pg.screenshot(path=f"/home/claude/shots/{name}_{tag}.png", full_page=True)
                await pg.close()
        await b.close()
asyncio.run(main())
