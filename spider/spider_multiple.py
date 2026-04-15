import json
import time
import random
import os
import sys

print("脚本开始初始化...")
print("当前目录:", os.getcwd())
print("Python版本:", sys.version)

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import csv
import pandas as pd

# 禁用Django相关代码，专注于爬取数据
django_available = False
print("禁用Django相关代码，专注于爬取数据")

class Spider(object):
    def __init__(self, keyword, page):
        self.keyword = keyword
        self.page = page
        self.spiderUrl = "https://www.zhipin.com/web/geek/job?query=%s&city=100010000&page=%s"
    
    def start_browser(self):
        """启动浏览器"""
        option = webdriver.ChromeOptions()
        option.add_experimental_option("excludeSwitches", ['enable-automation'])
        # 添加无头模式，避免在无图形界面环境中运行失败
        option.add_argument('--headless')
        option.add_argument('--no-sandbox')
        option.add_argument('--disable-dev-shm-usage')
        
        # 修改用户代理，模拟真实浏览器行为
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.127 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.84 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.102 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/97.0.4692.99 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.4638.69 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Firefox/94.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/96.0.1054.62 Safari/537.36"
        ]
        user_agent = random.choice(user_agents)
        option.add_argument(f'user-agent={user_agent}')
        
        # 添加代理IP设置（如果有代理服务器）
        # 这里使用示例代理，实际使用时需要替换为有效的代理IP
        # proxies = [
        #     "http://127.0.0.1:7890",
        #     "http://127.0.0.1:7891",
        #     "http://127.0.0.1:7892"
        # ]
        # proxy = random.choice(proxies)
        # option.add_argument(f'--proxy-server={proxy}')
        
        # 添加其他反爬措施
        option.add_argument('--disable-blink-features=AutomationControlled')
        option.add_experimental_option('useAutomationExtension', False)
        
        from selenium.webdriver.chrome.service import Service as ChromeService
        from webdriver_manager.chrome import ChromeDriverManager
        s = ChromeService(ChromeDriverManager().install())
        browser = webdriver.Chrome(service=s, options=option)
        return browser
    
    def crawl_page(self, page):
        """爬取指定页面"""
        try:
            browser = self.start_browser()
            url = self.spiderUrl % (self.keyword, page)
            print(f'爬取页面: {url}')
            browser.get(url)
            
            # 增加随机等待时间，避免触发反爬机制
            wait_time = random.randint(20, 40)  # 增加等待时间
            print(f"等待 {wait_time} 秒...")
            time.sleep(wait_time)
            
            job_list = browser.find_elements(by=By.XPATH, value="//ul[@class='job-list-box']/li")
            print(f"找到 {len(job_list)} 个职位")
            
            jobs_data = []
            for index, job in enumerate(job_list):
                try:
                    print(f"爬取第 {index + 1} 条数据")
                    job_data = []
                    
                    # 工作名字
                    title = job.find_element(by=By.XPATH,
                                             value=".//div[contains(@class,'job-title')]/span[@class='job-name']").text
                    
                    # 地址
                    addresses = job.find_element(by=By.XPATH,
                                               value=".//div[contains(@class,'job-title')]//span[@class='job-area']").text.split('·')
                    address = addresses[0]
                    # 行政区
                    dist = addresses[1] if len(addresses) > 1 else ''
                    
                    # 工作类型
                    job_type = self.keyword
                    
                    # 学历和工作经验
                    tag_list = job.find_elements(by=By.XPATH,
                                                 value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li")
                    if len(tag_list) == 2:
                        educational = job.find_element(by=By.XPATH,
                                                       value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li[2]").text
                        work_experience = job.find_element(by=By.XPATH,
                                                          value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li[1]").text
                    else:
                        educational = job.find_element(by=By.XPATH,
                                                       value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li[3]").text
                        work_experience = job.find_element(by=By.XPATH,
                                                          value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li[2]").text
                    
                    # HR信息
                    hr_work = job.find_element(by=By.XPATH,
                                              value=".//div[contains(@class,'job-info')]/div[@class='info-public']/em").text
                    hr_name = job.find_element(by=By.XPATH,
                                              value=".//div[contains(@class,'job-info')]/div[@class='info-public']").text
                    
                    # 工作标签
                    work_tag = job.find_elements(by=By.XPATH,
                                                value="./div[contains(@class,'job-card-footer')]/ul[@class='tag-list']/li")
                    work_tag = '|'.join(list(map(lambda x: x.text, work_tag)))
                    
                    # 薪资
                    salaries = job.find_element(by=By.XPATH,
                                                value=".//div[contains(@class,'job-info')]/span[@class='salary']").text
                    # 是否为实习单位
                    pratice = 0
                    if 'K' in salaries:
                        salaries = salaries.split('·')
                        if len(salaries) == 1:
                            salary = list(map(lambda x: int(x) * 1000, salaries[0].replace('K', '').split('-')))
                            salary_month = '0薪'
                        else:
                            salary = list(map(lambda x: int(x) * 1000, salaries[0].replace('K', '').split('-')))
                            salary_month = salaries[1]
                    else:
                        salary = list(map(lambda x: int(x), salaries.replace('元/天', '').split('-')))
                        salary_month = '0薪'
                        pratice = 1
                    
                    # 公司名称
                    company_title = job.find_element(by=By.XPATH, value=".//h3[@class='company-name']/a").text
                    # 公司头像
                    company_avatar = job.find_element(by=By.XPATH,
                                                     value=".//div[contains(@class,'job-card-right')]//img").get_attribute("src")
                    
                    # 公司信息
                    company_info_list = job.find_elements(by=By.XPATH,
                                                        value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li")
                    if len(company_info_list) == 3:
                        company_nature = job.find_element(by=By.XPATH,
                                                         value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[1]").text
                        company_status = job.find_element(by=By.XPATH,
                                                         value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[2]").text
                        try:
                            company_people = list(map(lambda x: int(x), job.find_element(by=By.XPATH,
                                                                                        value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[3]").text.replace('人', '').split('-')))
                        except:
                            company_people = [0, 10000]
                    else:
                        company_nature = job.find_element(by=By.XPATH,
                                                         value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[1]").text
                        company_status = "未融资"
                        try:
                            company_people = list(map(lambda x: int(x), job.find_element(by=By.XPATH,
                                                                                        value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[2]").text.replace('人', '').split('-')))
                        except:
                            company_people = [0, 10000]
                    
                    # 公司标签
                    try:
                        company_tag = job.find_element(by=By.XPATH,
                                                      value="./div[contains(@class,'job-card-footer')]/div[@class='info-desc']").text
                        if company_tag:
                            company_tag = json.dumps(company_tag.split(','))
                        else:
                            company_tag = '无'
                    except:
                        company_tag = '无'
                    
                    # 详情地址
                    detail_url = job.find_element(by=By.XPATH,
                                                 value="./div[@class='job-card-body clearfix']/a").get_attribute('href')
                    # 公司详情
                    company_url = job.find_element(by=By.XPATH, value="//h3[@class='company-name']/a").get_attribute('href')
                    
                    # 收集数据
                    job_data.append(title)
                    job_data.append(address)
                    job_data.append(job_type)
                    job_data.append(educational)
                    job_data.append(work_experience)
                    job_data.append(work_tag)
                    job_data.append(str(salary))
                    job_data.append(salary_month)
                    job_data.append(company_tag)
                    job_data.append(hr_work)
                    job_data.append(hr_name)
                    job_data.append(pratice)
                    job_data.append(company_title)
                    job_data.append(company_avatar)
                    job_data.append(company_nature)
                    job_data.append(company_status)
                    job_data.append(str(company_people))
                    job_data.append(detail_url)
                    job_data.append(company_url)
                    job_data.append(dist)
                    
                    jobs_data.append(job_data)
                    
                except Exception as e:
                    print(f"爬取第 {index + 1} 条数据时出错: {e}")
                    continue
            
            # 关闭浏览器
            browser.quit()
            return jobs_data
            
        except Exception as e:
            print(f"爬取第 {page} 页时出错: {e}")
            return []
    
    def save_to_csv(self, rows, filename):
        """保存数据到CSV文件"""
        with open(filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(rows)
    
    def init_csv(self, filename):
        """初始化CSV文件"""
        if not os.path.exists(filename):
            with open(filename, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["title","address","type","educational","workExperience","workTag","salary","salaryMonth",
                                 "companyTags","hrWork","hrName","pratice","companyTitle","companyAvatar","companyNature",
                                 "companyStatus","companyPeople","detailUrl","companyUrl","dist"])
    
    def save_to_sql(self, filename):
        """将数据导入到数据库"""
        if not django_available:
            print("Django不可用，跳过数据库导入")
            return 0
            
        try:
            df = pd.read_csv(filename)
            print(f"原始数据条数: {df.shape[0]}")
            
            # 只删除完全为空的行
            df.dropna(how='all', inplace=True)
            print(f"删除空行后数据条数: {df.shape[0]}")
            
            # 删除重复行
            df.drop_duplicates(inplace=True)
            print(f"删除重复行后数据条数: {df.shape[0]}")
            
            # 导入数据到数据库
            for _, row in df.iterrows():
                try:
                    JobInfo.objects.create(
                        title=row['title'],
                        address=row['address'],
                        type=row['type'],
                        educational=row['educational'],
                        workExperience=row['workExperience'],
                        workTag=row['workTag'],
                        salary=row['salary'],
                        salaryMonth=row['salaryMonth'],
                        companyTags=row['companyTags'],
                        hrWork=row['hrWork'],
                        hrName=row['hrName'],
                        pratice=row['pratice'],
                        companyTitle=row['companyTitle'],
                        companyAvatar=row['companyAvatar'],
                        companyNature=row['companyNature'],
                        companyStatus=row['companyStatus'],
                        companyPeople=row['companyPeople'],
                        detailUrl=row['detailUrl'],
                        companyUrl=row['companyUrl'],
                        dist=row['dist']
                    )
                except Exception as e:
                    print(f"导入数据时出错: {e}")
                    continue
            
            print(f"成功导入 {df.shape[0]} 条数据到数据库")
            return df.shape[0]
            
        except Exception as e:
            print(f"导入数据到数据库时出错: {e}")
            return 0

def crawl_multiple_keywords(keywords, max_pages=50):
    """爬取多个关键词的数据"""
    total_data = 0
    csv_filename = './temp_multiple.csv'
    
    # 初始化CSV文件
    spider = Spider(keywords[0], 1)
    spider.init_csv(csv_filename)
    
    for keyword in keywords:
        print(f"\n开始爬取关键词: {keyword}")
        spider = Spider(keyword, 1)
        
        for page in range(1, max_pages + 1):
            print(f"\n爬取第 {page} 页")
            jobs_data = spider.crawl_page(page)
            
            if jobs_data:
                spider.save_to_csv(jobs_data, csv_filename)
                total_data += len(jobs_data)
                print(f"已爬取 {len(jobs_data)} 条数据，累计 {total_data} 条")
            
            # 增加页面间的等待时间，进一步减少被反爬的风险
            wait_time = random.randint(45, 90)
            print(f"页面间等待 {wait_time} 秒...")
            time.sleep(wait_time)
    
    # 导入数据到数据库
    print(f"\n爬取完成，共获取 {total_data} 条数据")
    print("开始导入数据到数据库...")
    imported = spider.save_to_sql(csv_filename)
    
    # 删除临时文件
    if os.path.exists(csv_filename):
        os.remove(csv_filename)
    
    return imported

if __name__ == '__main__':
    print("脚本开始运行...")
    
    # 增加关键词列表，包含多个热门技术职位
    keywords = ["Python", "Java", "前端", "数据分析", "人工智能", "大数据", "后端", "测试", "运维", "产品经理"]
    max_pages = 100
    
    print(f"开始爬取 {len(keywords)} 个关键词，每个关键词爬取 {max_pages} 页")
    
    try:
        imported = crawl_multiple_keywords(keywords, max_pages)
        print(f"最终导入数据库 {imported} 条数据")
    except Exception as e:
        print(f"运行出错: {e}")
        import traceback
        traceback.print_exc()
