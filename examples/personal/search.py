import json

def run1():
    file_path = '1.json'
    html_path = 'google_search.html'
    page_source = ''
    with open(file_path,"r",encoding="utf-8") as f:
          data = json.load(f)
          page_source = data['pageSource']
    with open(html_path, "w", encoding='utf-8') as f:
          f.write(page_source)

from bs4 import BeautifulSoup
import re
def parse_results(html_content):
        """解析Google搜索结果页面"""
        soup = BeautifulSoup(html_content, 'html.parser')
        results = []
        
        # 查找所有搜索结果（需要根据Google的实际HTML结构调整
        search_div = soup.find('div', id='search')
        search_results = search_div.find_all('div', attrs={'data-rpos': True})
        valid_results = []
        for result in search_results:
            rpos = result.get('data-rpos', '')
            rpos_int = int(rpos)
            if rpos_int < 0:
                continue
            
            # People Also Ask
            if result.find('div', attrs={'data-initq': True}):
                 continue
            valid_results.append(result)

        for position, result in enumerate(valid_results, 1):
            try:
                # 提取标题
                title_elem = result.find('h3')
                if not title_elem:
                       title_elem = result.find('div', attrs={'role': 'heading'})
                if not title_elem:
                       title_elem = result.find('div', class_='tNxQIb ynAwRc OSrXXb')
                title = title_elem.get_text() if title_elem else 'N/A'
                
				# 提取描述
                desc_elem = result.find('div', class_='VwiC3b')  # Google描述的类名
                if not desc_elem:
                      desc_elem = result.find('div', class_='vqseUe')
                if not desc_elem:
                      desc_elem = result.find('div', class_='qCr3Hd vwPXuf')
                if not desc_elem:
                      desc_elem = result.find('div', class_='ITZIwc p4wth')
                description = 'N/A'
                if desc_elem:
                    desc_copy = desc_elem.__copy__()
                    for a_tag in desc_copy.find_all('a'):
                        a_tag.decompose()  # 删除a标签
                    description = desc_copy.get_text(separator=' ', strip=True)
                
                # 提取链接
                link_elem = result.find('a')
                url = link_elem.get('href') if link_elem else 'N/A'
                # 清理Google的URL重定向
                if url.startswith('/url?q='):
                    url = re.search(r'/url\?q=([^&]+)', url).group(1)
                
                # 创建结果字典
                result_data = {
                    'position': position,
                    'title': title,
                    'url': url,
                    'description': description
                }
                
                results.append(result_data)
                
            except Exception as e:
                print(f"解析第{position}个结果时出错: {e}")
                continue
        
        return results

def run2():
    html_path = 'google_search.html'
    page_source = ''
    with open(html_path, "r", encoding='utf-8') as f:
           page_source = f.read()
    results = parse_results(page_source)
    print(json.dumps(results, ensure_ascii=False, indent=2))

def run3():
    file_path = '1.json'
    html_path = 'camunda.html'
    page_source = ''
    with open(file_path,"r",encoding="utf-8") as f:
          data = json.load(f)
          page_source = data['pageSource']
    with open(html_path, "w", encoding='utf-8') as f:
          f.write(page_source)

def html2md(source):
    import html2text
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(source, 'html.parser')
    title = soup.title.string if soup.title else "" 
    
    description = ""
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    if meta_desc and meta_desc.get('content'):
        description = meta_desc.get('content')

    h = html2text.HTML2Text()
    h.ignore_links = False
    body_markdown = h.handle(str(soup.body)) if soup.body else ""
    final_markdown = f"""---
title: {title}
description: {description}
---

{body_markdown}
"""
    return final_markdown

def run4():
    
    html_path = 'camunda.html'
    page_source = ''
    with open(html_path, "r", encoding='utf-8') as f:
           page_source = f.read()
    
    markdown = html2md(page_source)
    with open('camunda.md', "w", encoding="utf-8") as f:
         f.write(markdown)

if __name__ == '__main__':
	run2()