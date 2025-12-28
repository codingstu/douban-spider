import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import re


def get_douban_top250():
    base_url = "https://movie.douban.com/top250"

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    all_movies = []
    print("🚀 开始运行：正则人数版 + 简介增强版...")

    for page in range(0, 250, 25):
        print(f"正在抓取第 {page // 25 + 1} 页...")
        url = f"{base_url}?start={page}"

        try:
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            items = soup.find_all('div', class_='item')

            for item in items:
                # ---------------------------------------------------
                # 1. 基础信息
                # ---------------------------------------------------
                rank = item.find('em').text
                title = item.find('span', class_='title').text
                link = item.find('div', class_='hd').a['href']
                rating = item.find('span', class_='rating_num').text

                # ---------------------------------------------------
                # 2. 评价人数
                # ---------------------------------------------------
                full_text = item.get_text()
                # 匹配：数字+逗号 (如 1,234,567)
                match = re.search(r'([0-9,]+)人评价', full_text)
                if match:
                    rate_count = match.group(1) + "人评价"
                else:
                    rate_count = "0人评价"

                # ---------------------------------------------------
                # 3. 简介
                # ---------------------------------------------------
                quote = "暂无简介"
                # 优先找标准位置
                quote_tag = item.find('span', class_='inq')
                if quote_tag:
                    quote = quote_tag.text
                else:
                    bd_div = item.find('div', class_='bd')
                    if bd_div:
                        p_quote = bd_div.find('p', class_='quote')
                        if p_quote:
                            # p标签里可能包含 span，用 get_text 能全部拿出来
                            quote = p_quote.get_text(strip=True)

                print(f"抓取: {title} | {rate_count} | {quote}")

                all_movies.append({
                    '序号': rank,
                    '电影名称': title,
                    '评分': rating,
                    '评价人数': rate_count,
                    '简介': quote,
                    '详情链接': link
                })

            time.sleep(random.uniform(1, 2))

        except Exception as e:
            print(f"❌ 错误: {e}")
            continue

    # 保存文件
    if all_movies:
        df = pd.DataFrame(all_movies)
        df.to_excel("Top250_Perfect.xlsx", index=False)
        print(f"\n✅ 完成！已保存至 Top250_Perfect.xlsx")


if __name__ == "__main__":
    get_douban_top250()
