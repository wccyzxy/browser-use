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
1. Go to https://www.goo-net-exchange.com/
2. Select a make 'SUBARU'
3. Select a model 'SAMBAR TRUCK'
4. Click search
5. Extract all car detail url in current page, return as a array.(If not start with host, add host to url)
6. Extract current page_num
7. Click next page_num
"""

	task = """
Execute the web data extraction task based on the following steps:

1. **Navigate to target page**:
   - Go to URL: https://www.goo-net-exchange.com/usedcars/SUBARU/SAMBAR_TRUCK/700050663330251102001/

2. **Extract unique identifier**:
   - Find and extract the unique identifier for this item from the page content

3. **Extract item information**:
   - Extract specified fields following these rules:

   **Data Extraction Rules**:
   - **Hierarchical Structure**: If the page content has clear hierarchy, preserve hierarchical relationships. Use section or category names as keys, and corresponding information within that section as values
   
   - **Atomic Data Principle**:
     - All composite data must be split into the most fundamental, indivisible units
     - Date Fields: Must be decomposed into three separate atomic fields: year, month, day
     - Fields with Units: Must be decomposed into two atomic fields: value (numerical) and unit
     - Address Fields: All composite address fields must be decomposed into atomic components based on the target country's standard format (postal code, prefecture, city, street address, etc.)
   
   - **Empty Value Handling**: If a field has no value, retain the field with value as null
   
   - **Image Information**: Extract all relevant image URLs and store them as an array under the field "images"
   
   - **Boolean Attributes**: For attributes distinguished by styles or icons, use the attribute name as field name and assign value as true or false

4. **Save Data**:
   - Save all extracted data in JSON format, ensuring field structure is clear and complies with the above specifications
"""
	task = """
1. Go to URL: https://www.goo-net-exchange.com/usedcars/SUBARU/SAMBAR_TRUCK/700050663330251102001/
2. Save page html code to test.html
3. Generate Python extraction code, using BeautifulSoup to extract all relevant item information
"""

	task = """
1. Go to https://www.goo-net-exchange.com/
"""
	agent = Agent(
		task=task,
		llm=llm,
		use_vision=False,
		extend_system_message=extend_system_message,
	)
	history = await agent.run()

	# Get usage from history
	print(f"Token usage: {history.usage}")

	# Or get from usage summary
	usage_summary = await agent.token_cost_service.get_usage_summary()
	print(f"Usage summary: {usage_summary}")


asyncio.run(main())
