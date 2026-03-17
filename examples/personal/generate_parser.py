import asyncio
import os

from browser_use import Agent
from browser_use.llm import ChatDeepSeek

# Add your custom instructions
extend_system_message = """
Remember the most important rules: 
1. When performing a search task, open https://www.google.com/ first for search. 
2. Final output.
"""
deepseek_api_key = os.getenv('DEEPSEEK_API_KEY')
if deepseek_api_key is None:
	print('Make sure you have DEEPSEEK_API_KEY:')
	print('export DEEPSEEK_API_KEY=your_key')
	exit(0)

os.environ['HTTP_PROXY'] = 'http://127.0.0.1:10809'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:10809'
os.environ['NO_PROXY'] = 'localhost,127.0.0.1,::1'

async def main():
	llm = ChatDeepSeek(
		base_url='https://api.deepseek.com/v1',
		model='deepseek-chat',
		api_key=deepseek_api_key,
	)

	task = """
1. Go to URL: https://www.goo-net-exchange.com/usedcars/SUBARU/SAMBAR_TRUCK/700050663330251102001/
2. Gnerate parser with filename 'goo_net_exchange_parser.py'
"""
	agent = Agent(
		task=task,
		llm=llm,
		use_vision=False,
		extend_system_message=extend_system_message,
	)
	history = await agent.run()


asyncio.run(main())
