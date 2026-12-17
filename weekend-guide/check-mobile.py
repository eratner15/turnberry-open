from playwright.sync_api import sync_playwright
import sys, time, pathlib, os

url = sys.argv[1] if len(sys.argv) > 1 else "build"


def test(p, device):
    ios = device.startswith("iPhone")
    b = (
        p.webkit.launch()
        if ios
        else p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    )
    t = b.new_page(**p.devices[device])
    t.set_default_timeout(3500)
    errors = []
    t.on("pageerror", lambda e: errors.append(str(e)))
    L = t.locator

    def check(name):
        w = t.evaluate(
            """()=>[innerWidth,document.documentElement.scrollWidth,Array.from(document.querySelectorAll('#views button')).map(b=>b.offsetTop),Array.from(document.querySelectorAll('button,select')).filter(e=>e.offsetWidth&&e.offsetHeight<43).map(e=>e.innerText.slice(0,14))]"""
        )
        assert not w[3], (name, "short controls", w[3])
        assert w[0] >= w[1] and len(set(w[2])) == 1 and not errors, errors
        assert not any(x in L("body").inner_text() for x in ["NaN", "undefined"])

    def nav(n):
        L("#views button").nth(n).tap()
        assert L("#views button").nth(n).get_attribute("aria-pressed") == "true"
        assert -1 <= L("h2").first.bounding_box()["y"] < 200

    try:
        if url == "build":
            t.set_content(pathlib.Path("dist/index.html").read_text())
        else:
            r = t.goto(url, timeout=20000)
        assert (
            url == "build"
            or r.status == 200
            and r.body() == pathlib.Path("dist/index.html").read_bytes()
        )
        check("start")
        for d in [0, 1]:
            L("[data-d]").nth(d).tap()
            assert L(".rankbox tbody tr").count() == 24
            for i in [1, 3, 4, 2]:
                L('[data-sort="%d"]' % i).tap()
                vals = [
                    float(s.strip("%"))
                    for s in L(
                        ".rankbox tbody td:nth-child(%d)" % (i + 1)
                    ).all_inner_texts()
                ]
                assert vals == sorted(vals, reverse=i != 1)
            L(".rankbox tbody tr").nth(16).locator("td").nth(2).tap()
            assert L("dialog").is_visible()
            L("#sheet #pick").select_option("18B")
            assert "Team 18B" in L("#sheet").inner_text()
            check("sheet")
            L("#dismiss").tap()
            assert not L("dialog").is_visible()
            nav(0)
            L("#compare").tap()
            L("#pair1").select_option("11B")
            assert L(".matchup").count() == 2
            check("compare")
            nav(1)
            L("#pick").select_option("1A")
            assert "Team 1A" in L(".course").inner_text()
            assert L("tbody tr").count() == 18
            check("holes")
            nav(2)
            for n in range(5):
                L("#plan").select_option(index=n)
                check("card" if n == 0 else "strategy")
            nav(3)
            for n in range(6):
                L("#market").select_option(index=n)
                assert L("[data-ticket]").count() == 5
            check("pool")
            L(".offer summary").nth(2).tap()
            L('[data-ticket="2"]').tap()
            assert L("#plan").evaluate("e=>e.selectedIndex") == 2
            nav(4)
            L("[data-d]").nth(d).tap()
            L("#adjustTeam").select_option("1A")
            L("#adjustVal").fill("-6")
            start = time.monotonic()
            L("#run").tap()
            assert "Your simulation" in L("#localResults").inner_text()
            print("seconds", round(time.monotonic() - start, 2))
            assert L("#localResults tbody tr").count() == 24
            assert L("#localResults tbody tr").first.inner_text().startswith("1A")
            assert (
                "Team 1A" in L(".simnote").inner_text()
                and L(".simnote").bounding_box()["y"] < t.viewport_size["height"] - 40
            )
            check("sim")
            L("#adjustTeam").select_option("3B")
            assert "Team 3B" in L(".simnote").inner_text()
            L("#reset").tap()
            assert (
                "Published baseline" in L("#localResults").inner_text()
                and L("#adjustVal").input_value() == "0"
            )
            nav(0)
        assert not errors, errors
        print("PASS", device, flush=True)
    finally:
        b.close()


with sync_playwright() as p:
    for device in ["iPhone SE", "Pixel 7", "iPhone 13", "Galaxy S9+"]:
        test(p, device)
