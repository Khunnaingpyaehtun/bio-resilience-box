"""Optional local-browser checks. Requires Playwright Chromium installed."""
from pathlib import Path
import tempfile, subprocess, sys, time, urllib.request, socket
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    with socket.socket() as s:
        s.bind(("127.0.0.1",0)); port=s.getsockname()[1]
    base=f"http://127.0.0.1:{port}"
    server=subprocess.Popen([sys.executable,"run.py","--demo","--data-dir",temp,"--port",str(port)],cwd=root)
    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(base+"/api/status",timeout=.5).close(); break
            except OSError: time.sleep(.2)
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={"width":1440,"height":900})
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(base)
            # Public Health Hub: awareness + self-report without signing in
            page.get_by_role("button",name="Open community Health Hub · ကျန်းမာရေးစင်တာ").click()
            page.locator(".lang-trigger").click(); page.locator('.lang-item[data-id="en"]').click()
            page.locator(".portal-nav").get_by_role("button",name="Health awareness").click()
            assert page.locator(".media-card").count()==6
            page.locator(".media-card").first.get_by_role("button",name="Read more").click()
            page.locator("#modal").get_by_role("button").filter(has_text="Report it").click()
            page.locator("label.chip",has_text="Myself").click()
            page.locator("label.chip",has_text="Dizziness").click()
            page.locator("label.chip",has_text="Concern about low blood pressure").click()
            page.locator("#cp-systolic").wait_for()  # BP concern opens the optional reading section
            page.locator("#cp-message").fill("ဒီမနက်ကတည်းက ခေါင်းမူးနေပါတယ်။ SYNTH UI report")
            page.locator("#cp-form button[type=submit]").click()
            page.get_by_text("The report was not sent").wait_for()  # permission not given
            page.locator("input[name=permission_to_share]").check()
            page.locator("#cp-form button[type=submit]").click()
            page.locator(".receipt-code").wait_for()
            assert page.locator(".receipt-code").inner_text().startswith("BRB-")
            # Shared device: an unsent draft must not survive a staff sign-in
            page.on("dialog",lambda d:d.accept())
            page.get_by_role("button",name="Start a new report").click()
            page.locator("label.chip",has_text="Cough").click()
            page.get_by_role("button",name="Staff sign in").click()
            page.get_by_role("button",name="Open community Health Hub · ကျန်းမာရေးစင်တာ").click()
            page.locator(".portal-nav").get_by_role("button",name="Report a health concern").click()
            assert page.locator("#cp-form input:checked").count()==0, "Previous draft leaked"
            page.get_by_role("button",name="Staff sign in").click()
            page.get_by_role("button",name="Medic",exact=True).click()
            page.get_by_role("button",name="Sign in",exact=True).click()
            page.get_by_role("heading",name="Community health overview").wait_for()
            page.get_by_role("button",name="Register patient").click()
            page.locator("#f-alias").fill("SYNTH UI Test")
            page.get_by_role("button",name="Save patient").click()
            page.get_by_text("SYNTH UI Test",exact=True).wait_for()
            page.locator(".sidebar").get_by_role("button",name="Community reports",exact=True).click()
            page.get_by_role("button",name="Open").first.click()
            page.get_by_text("SYNTH UI report").wait_for()
            page.locator("#cr-review select[name=status]").select_option("IN_REVIEW")
            page.get_by_role("button",name="Save review").click()
            page.get_by_text("Review saved").wait_for()
            page.locator(".sidebar").get_by_role("button",name="Medical inventory",exact=True).click()
            page.locator(".viz-svg").wait_for(); assert page.locator(".viz-bar").count()==8
            for title in ["Medical inventory","Doctor handover","Environment & water","Wellness library","System"]:
                page.locator(".sidebar").get_by_role("button",name=title,exact=True).click()
                page.locator("main h1").wait_for()
                page.wait_for_timeout(150)
            page.set_viewport_size({"width":390,"height":844})
            page.locator(".mobile-nav").get_by_role("button",name="Home",exact=True).click()
            page.get_by_role("heading",name="Community health overview").wait_for()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), "Page overflows mobile viewport"
            # Patient role: own record + wellness library only
            pt=browser.new_page(viewport={"width":1280,"height":900})
            pt.on("pageerror",lambda e:errors.append(str(e)))
            pt.goto(base)
            pt.get_by_role("button",name="Patient",exact=True).click()
            pt.get_by_role("button",name="Sign in",exact=True).click()
            pt.get_by_role("heading",name="My health record").wait_for()
            pt.get_by_text("Learner A-014").wait_for()
            labels=[x.strip() for x in pt.locator(".sidebar .nav-button[data-page]").all_inner_texts()]
            assert labels==["My health record","Wellness library"],labels
            pt.locator(".sidebar").get_by_role("button",name="Wellness library",exact=True).click()
            pt.locator("main h1").wait_for()
            assert not errors,errors
            browser.close()
        print("UI smoke checks passed")
    finally:
        server.terminate();server.wait(timeout=10)
