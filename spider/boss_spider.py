#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BOSS直聘爬虫脚本
功能：爬取BOSS直聘的真实职位数据，并存入Django项目的SQLite数据库
"""

import requests
import random
import time
import re
import json
import logging
from bs4 import BeautifulSoup
import os
import sys

# 设置日志
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    handlers=[logging.StreamHandler()])
logger = logging.getLogger(__name__)

# 设置Django环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss直聘数据可视化分析.settings')

import django
django.setup()

from myApp.models import JobInfo

class BossSpider:
    def __init__(self):
        # 城市代码映射
        self.city_codes = {
            '全国': '100010000',
            '北京': '101010100',
            '上海': '101020100',
            '广州': '101280100',
            '深圳': '101280600',
            '杭州': '101210100',
            '成都': '101270100',
            '武汉': '101200100',
            '西安': '101110100',
            '南京': '101190100'
        }
        
        # User-Agent列表
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.127 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.84 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.102 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Firefox/94.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/96.0.1054.62 Safari/537.36"
        ]
        
        # 初始化统计数据
        self.total_count = 0
        self.success_count = 0
        self.failure_count = 0
    
    def get_headers(self):
        """生成随机请求头"""
        return {
            "User-Agent": random.choice(self.user_agents),
            "Referer": "https://www.zhipin.com",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Cache-Control": "max-age=0",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-User": "?1"
        }
    
    def parse_salary(self, salary_str):
        """解析薪资字符串"""
        if not salary_str:
            return ""
        # 去除无关字符
        salary_str = salary_str.strip()
        return salary_str
    
    def parse_address(self, address_str):
        """解析地址字符串"""
        if not address_str:
            return "", ""
        # 地址格式通常为 "城市·行政区"
        parts = address_str.split('·')
        if len(parts) >= 2:
            return parts[0], parts[1]
        return parts[0], ""
    
    def crawl_page(self, keyword, city, page):
        """爬取单个页面的数据"""
        city_code = self.city_codes.get(city, '100010000')  # 默认全国
        url = f"https://www.zhipin.com/c{city_code}/?query={keyword}&page={page}"
        
        try:
            headers = self.get_headers()
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            # 尝试不同的选择器来查找职位列表
            job_list = soup.select('.job-list ul li')
            
            # 如果没找到，尝试其他可能的选择器
            if not job_list:
                job_list = soup.select('.job-card-wrapper')
            if not job_list:
                job_list = soup.select('.job-item')
            if not job_list:
                job_list = soup.select('.position-list li')
            
            if not job_list:
                logger.warning(f"页面 {url} 没有找到职位列表")
                # 打印页面内容的前1000个字符，以便调试
                logger.debug(f"页面内容: {response.text[:1000]}...")
                return 0
            
            for job_item in job_list:
                try:
                    # 职位名称
                    title_elem = job_item.select_one('.job-name') or job_item.select_one('.position-name')
                    title = title_elem.text.strip() if title_elem else ""
                    
                    # 薪资
                    salary_elem = job_item.select_one('.salary')
                    salary = self.parse_salary(salary_elem.text.strip()) if salary_elem else ""
                    
                    # 地址
                    address_elem = job_item.select_one('.job-area') or job_item.select_one('.position-address')
                    address_str = address_elem.text.strip() if address_elem else ""
                    address, dist = self.parse_address(address_str)
                    
                    # 工作经验和学历
                    tag_list = job_item.select('.tag-list li') or job_item.select('.position-tag li')
                    work_experience = ""
                    educational = ""
                    if len(tag_list) >= 2:
                        work_experience = tag_list[0].text.strip()
                        educational = tag_list[1].text.strip()
                    
                    # 工作标签
                    work_tag_elems = job_item.select('.tag-list li') or job_item.select('.skill-tag li')
                    work_tag = "|".join([elem.text.strip() for elem in work_tag_elems])
                    
                    # 公司名称
                    company_title_elem = job_item.select_one('.company-name a') or job_item.select_one('.company-name')
                    company_title = company_title_elem.text.strip() if company_title_elem else ""
                    
                    # 公司信息
                    company_info_elems = job_item.select('.company-tag-list li') or job_item.select('.company-info li')
                    company_nature = ""
                    company_status = ""
                    company_people = ""
                    if len(company_info_elems) >= 3:
                        company_nature = company_info_elems[0].text.strip()
                        company_status = company_info_elems[1].text.strip()
                        company_people = company_info_elems[2].text.strip()
                    elif len(company_info_elems) == 2:
                        company_nature = company_info_elems[0].text.strip()
                        company_people = company_info_elems[1].text.strip()
                    
                    # 公司标签
                    company_tag_elem = job_item.select_one('.info-desc') or job_item.select_one('.company-desc')
                    company_tags = company_tag_elem.text.strip() if company_tag_elem else ""
                    
                    # HR信息
                    hr_info_elem = job_item.select_one('.info-public') or job_item.select_one('.recruiter-info')
                    hr_name = ""
                    hr_work = ""
                    if hr_info_elem:
                        hr_info = hr_info_elem.text.strip()
                        if '·' in hr_info:
                            parts = hr_info.split('·')
                            hr_work = parts[0].strip()
                            hr_name = parts[1].strip()
                    
                    # 详情链接
                    detail_url_elem = job_item.select_one('a')
                    detail_url = detail_url_elem.get('href') if detail_url_elem else ""
                    if detail_url and not detail_url.startswith('http'):
                        detail_url = f"https://www.zhipin.com{detail_url}"
                    
                    # 公司链接
                    company_url_elem = job_item.select_one('.company-name a')
                    company_url = company_url_elem.get('href') if company_url_elem else ""
                    if company_url and not company_url.startswith('http'):
                        company_url = f"https://www.zhipin.com{company_url}"
                    
                    # 是否为实习
                    pratice = 1 if "实习" in title else 0
                    
                    # 年终奖
                    salary_month = "12薪"  # 默认值
                    
                    # 创建JobInfo对象
                    job_info = JobInfo(
                        title=title,
                        address=address,
                        type=keyword,
                        educational=educational,
                        workExperience=work_experience,
                        workTag=work_tag,
                        salary=salary,
                        salaryMonth=salary_month,
                        companyTags=company_tags,
                        hrWork=hr_work,
                        hrName=hr_name,
                        pratice=pratice,
                        companyTitle=company_title,
                        companyAvatar="",  # 暂时为空
                        companyNature=company_nature,
                        companyStatus=company_status,
                        companyPeople=company_people,
                        detailUrl=detail_url,
                        companyUrl=company_url,
                        dist=dist
                    )
                    
                    # 保存到数据库
                    job_info.save()
                    self.success_count += 1
                    self.total_count += 1
                    
                    if self.total_count % 10 == 0:
                        logger.info(f"已爬取 {self.total_count} 条数据，成功: {self.success_count}, 失败: {self.failure_count}")
                    
                except Exception as e:
                    logger.error(f"解析职位数据时出错: {e}")
                    self.failure_count += 1
                    self.total_count += 1
                    continue
            
            # 随机等待，避免反爬
            wait_time = random.uniform(2, 5)
            time.sleep(wait_time)
            
            return len(job_list)
            
        except requests.RequestException as e:
            logger.error(f"请求页面 {url} 时出错: {e}")
            # 遇到请求错误，等待更长时间
            time.sleep(random.uniform(5, 10))
            return 0
        except Exception as e:
            logger.error(f"爬取页面 {url} 时出错: {e}")
            return 0
    
    def crawl(self, keywords, cities, max_pages=10):
        """爬取多个关键词和城市的数据"""
        logger.info(f"开始爬取，关键词: {keywords}, 城市: {cities}, 每页最大页数: {max_pages}")
        
        for keyword in keywords:
            logger.info(f"开始爬取关键词: {keyword}")
            
            for city in cities:
                logger.info(f"开始爬取城市: {city}")
                
                for page in range(1, max_pages + 1):
                    logger.info(f"爬取第 {page} 页")
                    
                    # 爬取当前页面
                    job_count = self.crawl_page(keyword, city, page)
                    
                    # 如果没有获取到职位，可能是没有更多数据了
                    if job_count == 0:
                        logger.info(f"城市 {city} 的关键词 {keyword} 没有更多数据了")
                        break
                    
                    # 避免请求过于频繁
                    time.sleep(random.uniform(3, 7))
        
        logger.info(f"爬取完成，总数据: {self.total_count}, 成功: {self.success_count}, 失败: {self.failure_count}")

if __name__ == "__main__":
    # 配置参数
    keywords = ["Python开发", "Java开发", "前端开发", "数据分析", "人工智能", "大数据", "后端开发", "测试工程师", "运维工程师", "产品经理",
                "C++开发", "Go开发", "PHP开发", "Android开发", "iOS开发", "UI设计", "UX设计", "数据挖掘", "算法工程师", "网络工程师"]
    cities = ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安", "南京", "重庆"]
    max_pages = 30  # 每个城市每个关键词爬取30页
    
    # 创建爬虫实例并开始爬取
    spider = BossSpider()
    spider.crawl(keywords, cities, max_pages)
    
    # 验证数据是否存入数据库
    total_in_db = JobInfo.objects.count()
    logger.info(f"数据库中现有职位数据: {total_in_db} 条")
