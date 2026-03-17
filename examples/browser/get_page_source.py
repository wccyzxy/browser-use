import asyncio
import os

from browser_use import Browser

os.environ['HTTP_PROXY'] = 'http://127.0.0.1:10809'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:10809'
os.environ['NO_PROXY'] = 'localhost,127.0.0.1,::1'


browser = Browser(
	headless=False,  # Show browser window
	window_size={'width': 1000, 'height': 700},  # Set window size
)

async def main():
	await browser.start()
	page = await browser.new_page('https://www.goo-net-exchange.com/usedcars/SUBARU/SAMBAR_TRUCK/700050663330251102001/')
	print('Waiting 10 seconds for page to load...')
	await asyncio.sleep(10)
	await browser.take_screenshot(path='screenshot.png')
	print('start get page source')
	source = await page.get_page_source()
	print(f'source: {source}')


if __name__ == '__main__':
	asyncio.run(main())