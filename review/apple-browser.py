"""Real browser tests against an isolated local fixture, not a deployed site."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

out = Path(os.getenv("QA_OUTPUT", "/tmp/asf-qa"))
out.mkdir(parents=True, exist_ok=True)
before = "http://127.0.0.1:8124/"
after = "http://127.0.0.1:8123/"
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (320, 360, 390, 1280):
        for theme in ("light", "dark"):
            context = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=theme, reduced_motion="reduce", has_touch=width <= 390)
            context.grant_permissions(["clipboard-read", "clipboard-write"], origin=after.rstrip("/"))
            page = context.new_page()
            if os.getenv("HAS_BASELINE") == "1":
                page.goto(before)
                page.screenshot(path=str(out / f"before-{width}-{theme}.png"), animations="disabled", full_page=True)
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(after)
            expect(page.locator("h1")).to_have_count(1)
            expect(page.locator("[data-asf-primary]")).to_have_count(1)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, theme)
            assert page.locator("[data-asf-primary]").evaluate("(e)=>getComputedStyle(e).transitionDuration==='0s'")
            actual = page.locator(".asf-workspace").evaluate("(e)=>getComputedStyle(e).backgroundColor")
            assert actual == ("rgb(255, 255, 255)" if theme == "light" else "rgb(35, 35, 38)"), (theme, actual)
            page.screenshot(path=str(out / f"after-{width}-{theme}.png"), animations="disabled", full_page=True)
            page.keyboard.press("Tab")
            expect(page.locator(".asf-skip")).to_be_focused()
            page.locator("[data-asf-primary]").click()
            expect(page.locator("#input")).to_be_visible()
            page.locator("#input").fill("hello world & friends")
            page.locator("#encode").click()
            expect(page.locator("#output")).to_have_value("hello%20world%20%26%20friends")
            page.locator("#input").fill("hello%20world%20%26%20friends")
            page.locator("#decode").click()
            expect(page.locator("#output")).to_have_value("hello world & friends")
            page.locator("#input").fill("%ZZ")
            page.locator("#decode").click()
            expect(page.locator("#output")).to_have_value("")
            expect(page.locator("#status")).to_contain_text("Invalid input")
            footer = page.locator(".asf-footer")
            expect(footer).to_be_visible()
            contact = footer.locator(".asf-contact")
            expect(contact).to_contain_text("WeChat:")
            expect(contact.locator("strong")).to_have_text("AIPMAndy")
            expect(contact.locator("strong")).to_be_visible()
            assert contact.locator("strong").evaluate("(e)=>getComputedStyle(e).userSelect !== 'none'")
            copy = footer.get_by_role("button", name="Copy WeChat ID", exact=True)
            expect(copy).to_be_visible()
            # Exercise the real Chromium clipboard on the local secure context.
            # Mobile widths use emulated touch, desktop uses keyboard activation.
            page.evaluate("navigator.clipboard.writeText('sentinel')")
            if width <= 390:
                copy.tap()
            else:
                copy.focus()
                expect(copy).to_be_focused()
                page.keyboard.press("Enter")
            expect(footer.locator("[data-asf-status]")).to_have_text("WeChat ID copied.")
            assert page.evaluate("navigator.clipboard.readText()") == "AIPMAndy"
            # Deterministic denial path, independent of host clipboard policy.
            page.evaluate("() => { Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText: async()=>{throw new Error('denied')}}}); }")
            copy.click()
            expect(footer.locator("[data-asf-status]")).to_contain_text("manually")
            expect(footer.locator("[data-asf-status]")).not_to_contain_text("copied.")
            for href in ("https://metaver.vip/","https://www.a6no1.cn/","https://metaver.vip/services"):
                link = footer.locator(f'a[href="{href}"]')
                expect(link).to_have_count(1)
                expect(link).to_be_visible()
                expect(link).to_be_enabled()
                link.click(trial=True)  # Actionability, not remote HTTP verification.
            page.screenshot(path=str(out / f"brand-{width}-{theme}.png"), animations="disabled", full_page=True)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors, errors
            context.close()
            print(f"PASS {width}px {theme}: actual URL codec, CTA, keyboard, visible brand links, real local Chromium clipboard, simulated denial, emulated touch on narrow viewports, reduced motion, overflow")
    browser.close()
