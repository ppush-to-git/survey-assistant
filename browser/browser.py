
from playwright.async_api import async_playwright


class BrowserManager:

    def __init__(self, headless=False):
        self.headless = headless

        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    async def start(self):
        """Initialize Playwright and launch Chromium."""

        if self.page is not None:
            return self.page

        self.playwright = await async_playwright().start()

        try:
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless
            )

            self.context = await self.browser.new_context()
            self.page = await self.context.new_page()

            return self.page

        except Exception:
            await self.close()
            raise

    async def navigate(self, url):
        """Navigate to a URL using the existing browser page."""

        if self.page is None:
            raise RuntimeError("Browser has not been started.")

        try:
            response = await self.page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=30000
            )

            return response

        except Exception as error:
            print(f"Navigation failed: {error}")
            return None

    async def get_title(self):
        """Return the current page title."""

        if self.page is None:
            raise RuntimeError("Browser has not been started.")

        return await self.page.title()

    async def close(self):
        """Cleanly shut down browser resources."""

        try:
            if self.context:
                await self.context.close()
        finally:
            self.context = None
            self.page = None

            try:
                if self.browser:
                    await self.browser.close()
            finally:
                self.browser = None

                if self.playwright:
                    await self.playwright.stop()

                self.playwright = None




async def main():
    browser_manager = BrowserManager()

    try:
        await browser_manager.start()

        url = input("Enter survey URL: ").strip()

        if not url:
            print("No URL provided.")
            return

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        response = await browser_manager.navigate(url)

        if response is None:
            print("Could not navigate to the requested URL.")
            return

        print("\nNavigation successful!")
        print("Status:", response.status)
        print("Current URL:", browser_manager.page.url)
        print("Page title:", await browser_manager.get_title())

        input("\nPress Enter to close the browser...")

    finally:
        await browser_manager.close()
        print("Browser closed successfully!")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())

