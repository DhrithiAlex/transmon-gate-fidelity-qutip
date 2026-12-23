"""Optional Chromium GUI smoke test on the local, dependency-free demo."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
def main():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        page=browser.new_page(viewport={"width":1360,"height":920},accept_downloads=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto((ROOT/"demo"/"index.html").as_uri())
        page.get_by_text("Completed · X gate · 20 ns").wait_for()
        assert page.locator("#fidelity").inner_text()=="99.98500%"
        page.select_option("#gate","H")
        assert page.locator("#export").is_disabled()
        page.click("button[type=submit]")
        assert page.locator("#fidelity").inner_text()=="99.97751%"
        page.locator("#duration").fill("19.732")
        page.click("button[type=submit]")
        assert "19.732 ns" in page.locator("#status").inner_text()
        assert page.locator("#export").is_enabled()
        page.locator("#t2").fill("101")
        page.click("button[type=submit]")
        assert "Physical constraint" in page.locator("#error").inner_text()
        assert page.locator("#export").is_disabled()
        page.click("#reset")
        assert page.locator("#fidelity").inner_text()=="99.98500%"
        with page.expect_download() as dl:page.click("#export")
        result=json.loads(Path(dl.value.path()).read_text())
        assert abs(result["r"]["fidelity"]-.999850022810159)<1e-12
        assert len(result["trajectory"])==101 and len(result["sweep"])==101
        for width in (390,768,1360):
            page.set_viewport_size({"width":width,"height":920})
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        assert page.locator("#trajectory").evaluate("(c)=>c.width>0 && c.height>0")
        assert not errors,errors
        print("Chromium UI smoke: baseline, H gate, stale-state handling, rejected unphysical input, reset, exact JSON export, three viewport widths and canvas rendering passed.")
        page.goto((ROOT/"demo"/"standalone.html").as_uri())
        page.get_by_text("Completed · X gate · 20 ns").wait_for()
        page.select_option("#gate","H")
        page.click("button[type=submit]")
        assert page.locator("#fidelity").inner_text()=="99.97751%"
        assert not errors,errors
        print("Single-file HTML Run button passed.")
        browser.close()
if __name__=="__main__":main()
