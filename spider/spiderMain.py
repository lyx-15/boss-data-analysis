import json
import time

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import csv
import pandas as pd
import os
import django
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss直聘数据可视化分析.settings')
django.setup()
# 但是还是需要在文件开头添加两行配置环境变量的配置语句，让程序知道该去哪儿寻找 models 中的文件。
from myApp.models import *

class spider(object):
    def __init__(self,type,page):
        self.type = type
        self.page = page
        self.spiderUrl = "https://www.zhipin.com/web/geek/job?query=%s&city=100010000&page=%s"

    def startBrower(self):
        option = webdriver.ChromeOptions()
        # option.add_experimental_option("debuggerAddress", "localhost:9222")
        option.add_experimental_option("excludeSwitches", ['enable-automation'])
        # 添加无头模式，避免在无图形界面环境中运行失败
        option.add_argument('--headless')
        option.add_argument('--no-sandbox')
        option.add_argument('--disable-dev-shm-usage')
        
        # 修改用户代理，模拟真实浏览器行为
        user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.127 Safari/537.36"
        option.add_argument(f'user-agent={user_agent}')
        
        # 可以在这里添加代理IP设置
        # 例如：option.add_argument('--proxy-server=http://127.0.0.1:7890')
        
        from selenium.webdriver.chrome.service import Service as ChromeService
        from webdriver_manager.chrome import ChromeDriverManager
        s = ChromeService(ChromeDriverManager().install())
        brower = webdriver.Chrome(service=s, options=option)
        return brower

    def main(self,**info):
        # 使用循环代替递归，避免栈溢出
        while self.page <= info['page']:
            try:
                brower = self.startBrower()
                print('列表页面URL:' + self.spiderUrl % (self.type,self.page))
                brower.get(self.spiderUrl % (self.type,self.page))
                # 增加随机等待时间，避免触发反爬机制
                import random
                wait_time = random.randint(15, 30)
                print(f"等待 {wait_time} 秒...")
                time.sleep(wait_time)
                job_list = brower.find_elements(by=By.XPATH, value="//ul[@class='job-list-box']/li")
                for index,job in enumerate(job_list):
                    try:
                        print("爬取的是第 %d 条" % (index + 1))
                        jobData = []
                        # title  工作名字
                        title = job.find_element(by=By.XPATH,
                                                 value=".//div[contains(@class,'job-title')]/span[@class='job-name']").text
                        # address  地址
                        addresses = job.find_element(by=By.XPATH,
                                                   value=".//div[contains(@class,'job-title')]//span[@class='job-area']").text.split(
                            '·')
                        address = addresses[0]
                        # dist 行政区
                        if len(addresses) != 1:dist = addresses[1]
                        else: dist = ''
                        # type  工作类型
                        type = self.type

                        tag_list = job.find_elements(by=By.XPATH,
                                                     value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li")
                        if len(tag_list) == 2:
                            educational = job.find_element(by=By.XPATH,
                                                           value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li[2]").text
                            workExperience = job.find_element(by=By.XPATH,
                                                              value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li[1]").text
                        else:
                            educational = job.find_element(by=By.XPATH,
                                                           value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li[3]").text
                            workExperience = job.find_element(by=By.XPATH,
                                                              value=".//div[contains(@class,'job-info')]/ul[@class='tag-list']/li[2]").text
                        # hr
                        hrWork = job.find_element(by=By.XPATH,
                                                  value=".//div[contains(@class,'job-info')]/div[@class='info-public']/em").text
                        hrName = job.find_element(by=By.XPATH,
                                                  value=".//div[contains(@class,'job-info')]/div[@class='info-public']").text

                        # workTag 工作标签
                        workTag = job.find_elements(by=By.XPATH,
                                                    value="./div[contains(@class,'job-card-footer')]/ul[@class='tag-list']/li")
                        workTag = '|'.join(list(map(lambda x: x.text, workTag)))

                        # salary 薪资
                        salaries = job.find_element(by=By.XPATH,
                                                    value=".//div[contains(@class,'job-info')]/span[@class='salary']").text
                        # 是否为实习单位
                        pratice = 0
                        if salaries.find('K') != -1:
                            salaries = salaries.split('·')
                            if len(salaries) == 1:
                                salary = list(map(lambda x: int(x) * 1000, salaries[0].replace('K', '').split('-')))
                                salaryMonth = '0薪'
                            else:
                                # salaryMonth 年底多薪
                                salary = list(map(lambda x: int(x) * 1000, salaries[0].replace('K', '').split('-')))
                                salaryMonth = salaries[1]
                        else:
                            salary = list(map(lambda x: int(x), salaries.replace('元/天', '').split('-')))
                            salaryMonth = '0薪'
                            pratice = 1

                        # companyTitle 公司名称
                        companyTitle = job.find_element(by=By.XPATH, value=".//h3[@class='company-name']/a").text
                        # companyAvatar 公司头像
                        companyAvatar = job.find_element(by=By.XPATH,
                                                         value=".//div[contains(@class,'job-card-right')]//img").get_attribute(
                            "src")
                        companyInfoList = job.find_elements(by=By.XPATH,
                                                            value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li")
                        if len(companyInfoList) == 3:
                            companyNature = job.find_element(by=By.XPATH,
                                                             value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[1]").text
                            companyStatus = job.find_element(by=By.XPATH,
                                                             value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[2]").text
                            try:
                                companyPeople = list(map(lambda x: int(x), job.find_element(by=By.XPATH,
                                                                                            value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[3]").text.replace(
                                    '人', '').split('-')))
                            except:
                                companyPeople = [0, 10000]
                        else:
                            companyNature = job.find_element(by=By.XPATH,
                                                             value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[1]").text
                            companyStatus = "未融资"
                            try:
                                companyPeople = list(map(lambda x: int(x), job.find_element(by=By.XPATH,
                                                                                            value=".//div[contains(@class,'job-card-right')]//ul[@class='company-tag-list']/li[2]").text.replace(
                                    '人', '').split('-')))
                            except:
                                companyPeople = [0, 10000]
                        # companyTag 公司标签
                        companyTag = job.find_element(by=By.XPATH,
                                                      value="./div[contains(@class,'job-card-footer')]/div[@class='info-desc']").text
                        if companyTag:
                            companyTag = json.dumps(companyTag.split(','))
                        else:
                            companyTag = '无'

                        # 详情地址
                        detailUrl = job.find_element(by=By.XPATH,
                                                     value="./div[@class='job-card-body clearfix']/a").get_attribute('href')
                        # 公司详情
                        companyUrl = job.find_element(by=By.XPATH, value="//h3[@class='company-name']/a").get_attribute('href')

                        jobData.append(title)
                        jobData.append(address)
                        jobData.append(type)
                        jobData.append(educational)
                        jobData.append(workExperience)
                        jobData.append(workTag)
                        jobData.append(str(salary))  # 将列表转换为字符串
                        jobData.append(salaryMonth)
                        jobData.append(companyTag)
                        jobData.append(hrWork)
                        jobData.append(hrName)
                        jobData.append(pratice)
                        jobData.append(companyTitle)
                        jobData.append(companyAvatar)
                        jobData.append(companyNature)
                        jobData.append(companyStatus)
                        jobData.append(str(companyPeople))  # 将列表转换为字符串
                        jobData.append(detailUrl)
                        jobData.append(companyUrl)
                        jobData.append(dist)

                        self.save_to_csv(jobData)
                    except Exception as e:
                        print(f"爬取第 {index + 1} 条数据时出错: {e}")
                        pass
                
                # 关闭浏览器
                brower.quit()
                
                # 增加页码
                self.page += 1
            except Exception as e:
                print(f"爬取第 {self.page} 页时出错: {e}")
                # 增加页码，继续爬取下一页
                self.page += 1
                continue
        
        # 爬取完成后，导入数据到数据库
        print("爬取完成，开始导入数据到数据库...")
        self.save_to_sql()

    def save_to_csv(self,rowData):
        with open('./temp.csv', 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(rowData)

    def clear_numTemp(self):
        with open('./numTemp.txt','w',encoding='utf-8') as f:
            f.write('')

    def init(self):
        if not os.path.exists('./temp.csv'):
            with open('./temp.csv','a',newline='',encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["title","address","type","educational","workExperience","workTag","salary","salaryMonth",
                                 "companyTags","hrWork","hrName","pratice","companyTitle","companyAvatar","companyNature",
                                 "companyStatus","companyPeople","detailUrl","companyUrl","dist"])

    def save_to_sql(self):
        data = self.clearData()
        for job in data:
            JobInfo.objects.create(
                title=job[0],
                address = job[1],
                type = job[2],
                educational = job[3],
                workExperience = job[4],
                workTag = job[5],
                salary = job[6],
                salaryMonth = job[7],
                companyTags = job[8],
                hrWork = job[9],
                hrName = job[10],
                pratice = job[11],
                companyTitle = job[12],
                companyAvatar = job[13],
                companyNature = job[14],
                companyStatus = job[15],
                companyPeople = job[16],
                detailUrl = job[17],
                companyUrl = job[18],
                dist=job[19]
            )

        print("导入数据库成功")

        os.remove("./temp.csv")

    def clearData(self):
        df = pd.read_csv('./temp.csv')
        print(f"原始数据条数: {df.shape[0]}")
        
        # 尝试处理salaryMonth列，添加错误处理
        try:
            df['salaryMonth'] = df['salaryMonth'].astype(str).map(lambda x: x.replace('薪', '') if isinstance(x, str) else x)
        except Exception as e:
            print(f"处理salaryMonth列时出错: {e}")
        
        # 只删除完全为空的行
        df.dropna(how='all', inplace=True)
        print(f"删除空行后数据条数: {df.shape[0]}")
        
        # 删除重复行
        df.drop_duplicates(inplace=True)
        print(f"删除重复行后数据条数: {df.shape[0]}")
        
        print("总条数为%d" % df.shape[0])
        return df.values

def import_existing_data():
    """直接导入现有的temp.csv文件到数据库"""
    print("开始导入现有数据到数据库...")
    # 检查temp.csv文件是否存在
    if not os.path.exists('./temp.csv'):
        print("temp.csv文件不存在，无法导入数据")
        return
    
    # 创建spider对象
    spiderObj = spider("c", 1)
    # 直接调用save_to_sql方法导入数据
    try:
        spiderObj.save_to_sql()
        print("数据导入成功")
    except Exception as e:
        print(f"数据导入失败: {e}")

if __name__ == '__main__':
    print("脚本开始运行...")
    
    # 清空temp.csv文件，确保重新开始爬取
    if os.path.exists('./temp.csv'):
        print("删除旧的temp.csv文件")
        os.remove('./temp.csv')
    else:
        print("temp.csv文件不存在，创建新文件")
    
    print("创建spider对象...")
    spiderObj = spider("Python", 1);
    
    print("初始化CSV文件...")
    spiderObj.init()
    
    print("开始爬取数据...")
    # 只爬取1页，测试脚本是否能够正常运行
    spiderObj.main(page=1)
    # main方法中已经调用了save_to_sql()，不需要再次调用
    # spiderObj.save_to_sql()
    
    print("脚本运行完成")