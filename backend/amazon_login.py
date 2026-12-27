from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    try:  # your installed Chrome is blocked less often
        browser = p.chromium.launch(channel="chrome", headless=False)
    except Exception:
        browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    try:
        page.goto("https://www.amazon.in/", wait_until="domcontentloaded", timeout=60000)
    except Exception as e:
        print("\nAmazon did not load:", str(e).splitlines()[0])
        print("In the browser window, type amazon.in in the address bar and reload until it opens.")
    print("\nSign in to Amazon in the browser window.")
    input("When you are fully signed in, press ENTER here: ")
    if any(c["name"].startswith(("at-", "sess-at-")) for c in context.cookies()):
        context.storage_state(path="amazon_cookies.json")
        print("Login saved as amazon_cookies.json")
    else:
        print("You are not signed in, so nothing was saved.")
    browser.close()
