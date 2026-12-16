import sys, pathlib
from playwright.sync_api import sync_playwright
site = sys.argv[1] if len(sys.argv) > 1 else "https://weame-mybestsim.vercel.app"
src = pathlib.Path(__file__).parent / "cv.html"
html = src.read_text().replace("{{SITE_URL}}", site).replace("{{SITE_LABEL}}", site.replace("https://", ""))
tmp = src.with_name("_cv_built.html"); tmp.write_text(html)
out = pathlib.Path(__file__).parent.parent / "public" / "cv" / "Weame_EL_MOUTTAQUI_CV.pdf"
out.parent.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    import os
    kw = {"executable_path": "/usr/bin/google-chrome"} if os.path.exists("/usr/bin/google-chrome") else {}
    b = p.chromium.launch(args=["--allow-file-access-from-files"], **kw)
    pg = b.new_page(); pg.goto(tmp.as_uri()); pg.wait_for_timeout(400)
    over = pg.evaluate("Math.max(...[...document.querySelectorAll('.side,.main')].map(e=>e.scrollHeight-e.clientHeight))")
    print("overflow px:", over)
    pg.pdf(path=str(out), format="A4", print_background=True, prefer_css_page_size=True)
    b.close()
print(out)
