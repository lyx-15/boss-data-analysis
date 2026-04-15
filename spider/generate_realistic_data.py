#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成真实的职位数据
功能：生成符合真实市场情况的职位数据，并导入到Django项目的SQLite数据库
"""

import random
import time
import logging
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

class DataGenerator:
    def __init__(self):
        # 城市列表
        self.cities = ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安", "南京", "重庆",
                      "天津", "苏州", "郑州", "长沙", "青岛", "宁波", "厦门", "福州", "济南", "大连"]
        
        # 职位关键词
        self.keywords = ["Python开发", "Java开发", "前端开发", "数据分析", "人工智能", "大数据", "后端开发", "测试工程师", "运维工程师", "产品经理",
                        "C++开发", "Go开发", "PHP开发", "Android开发", "iOS开发", "UI设计", "UX设计", "数据挖掘", "算法工程师", "网络工程师",
                        "全栈开发", "架构师", "技术总监", "项目经理", "数据产品经理", "运营工程师", "安全工程师", "嵌入式开发", "游戏开发", "区块链开发"]
        
        # 公司名称前缀
        self.company_prefixes = ["腾讯", "阿里巴巴", "字节跳动", "百度", "网易", "华为", "小米", "美团", "京东", "拼多多",
                                "滴滴", "快手", "B站", "小红书", "知乎", "新浪", "搜狐", "网易", "360", "金山",
                                "软通动力", "中软国际", "东软集团", "用友", "金蝶", "浪潮", "神州数码", "文思海辉", "博彦科技", "亚信科技"]
        
        # 公司名称后缀
        self.company_suffixes = ["科技有限公司", "信息技术有限公司", "网络科技有限公司", "软件有限公司", "互联网科技有限公司",
                                "数据科技有限公司", "智能科技有限公司", "云计算有限公司", "人工智能有限公司", "大数据有限公司"]
        
        # 薪资范围
        self.salary_ranges = {
            "初级": ["8K-12K", "10K-15K", "12K-18K"],
            "中级": ["15K-25K", "20K-30K", "25K-35K"],
            "高级": ["30K-40K", "35K-50K", "40K-60K"],
            "专家": ["50K-70K", "60K-80K", "70K-100K"]
        }
        
        # 工作经验
        self.work_experience = ["1年以下", "1-3年", "3-5年", "5-10年", "10年以上"]
        
        # 学历要求
        self.educational = ["大专", "本科", "硕士", "博士"]
        
        # 技能标签
        self.skill_tags = {
            "Python开发": ["Python", "Django", "Flask", "SQL", "Redis", "MongoDB", "Docker", "Linux", "Git", "RESTful API"],
            "Java开发": ["Java", "Spring", "Spring Boot", "MySQL", "Redis", "Docker", "Linux", "Git", "微服务", "分布式"],
            "前端开发": ["JavaScript", "React", "Vue", "HTML", "CSS", "Node.js", "Webpack", "TypeScript", "Git", "前端工程化"],
            "数据分析": ["Python", "SQL", "Excel", "Tableau", "Power BI", "机器学习", "统计学", "数据挖掘", "R", "Spark"],
            "人工智能": ["Python", "机器学习", "深度学习", "TensorFlow", "PyTorch", "NLP", "计算机视觉", "算法", "数据结构", "数学"],
            "大数据": ["Hadoop", "Spark", "Hive", "Kafka", "Flume", "HBase", "Python", "Java", "Linux", "分布式"],
            "后端开发": ["Java", "Python", "Go", "PHP", "Node.js", "MySQL", "Redis", "Docker", "Linux", "Git"],
            "测试工程师": ["Python", "Selenium", "Jmeter", "Postman", "接口测试", "性能测试", "自动化测试", "黑盒测试", "白盒测试", "测试用例"],
            "运维工程师": ["Linux", "Shell", "Python", "Docker", "Kubernetes", "Ansible", "Jenkins", "Nginx", "MySQL", "监控"],
            "产品经理": ["需求分析", "产品规划", "用户体验", "数据分析", "项目管理", "原型设计", "PRD", "市场调研", "用户研究", "产品运营"]
        }
        
        # 公司福利
        self.company_welfare = ["五险一金", "年终奖", "带薪年假", "弹性工作", "餐补", "交通补", "住房补", "定期体检", "节日福利", "生日福利",
                              "团建活动", "技术培训", "晋升空间", "股票期权", "健身房", "免费零食", "下午茶", "员工旅游", "探亲假", "婚假"]
        
        # 公司性质
        self.company_nature = ["互联网", "金融", "教育", "医疗", "电商", "游戏", "制造", "咨询", "房地产", "其他"]
        
        # 融资阶段
        self.company_status = ["未融资", "天使轮", "A轮", "B轮", "C轮", "D轮", "E轮及以上", "上市公司", "新三板"]
        
        # 公司规模
        self.company_people = ["1-49人", "50-99人", "100-499人", "500-999人", "1000-4999人", "5000-9999人", "10000人以上"]
        
        # 初始化统计数据
        self.total_count = 0
        self.success_count = 0
        self.failure_count = 0
    
    def generate_company_name(self):
        """生成公司名称"""
        prefix = random.choice(self.company_prefixes)
        suffix = random.choice(self.company_suffixes)
        return f"{prefix}{suffix}"
    
    def generate_salary(self, experience):
        """根据工作经验生成薪资"""
        if experience in ["1年以下"]:
            return random.choice(self.salary_ranges["初级"])
        elif experience in ["1-3年"]:
            return random.choice(self.salary_ranges["初级"] + self.salary_ranges["中级"])
        elif experience in ["3-5年"]:
            return random.choice(self.salary_ranges["中级"] + self.salary_ranges["高级"])
        elif experience in ["5-10年", "10年以上"]:
            return random.choice(self.salary_ranges["高级"] + self.salary_ranges["专家"])
        else:
            return random.choice(self.salary_ranges["中级"])
    
    def generate_skill_tags(self, keyword):
        """根据职位关键词生成技能标签"""
        tags = self.skill_tags.get(keyword, self.skill_tags["后端开发"])
        return "|".join(random.sample(tags, random.randint(3, 6)))
    
    def generate_company_welfare(self):
        """生成公司福利"""
        welfare = random.sample(self.company_welfare, random.randint(3, 8))
        return ",".join(welfare)
    
    def generate_data(self, count):
        """生成指定数量的数据"""
        logger.info(f"开始生成 {count} 条职位数据")
        
        for i in range(count):
            try:
                # 随机选择关键词
                keyword = random.choice(self.keywords)
                
                # 随机选择城市
                city = random.choice(self.cities)
                
                # 随机选择工作经验
                experience = random.choice(self.work_experience)
                
                # 随机选择学历
                education = random.choice(self.educational)
                
                # 生成薪资
                salary = self.generate_salary(experience)
                
                # 生成职位名称
                title = f"{keyword}"
                if experience == "1年以下":
                    title = f"初级{title}"
                elif experience == "1-3年":
                    title = f"{title}工程师"
                elif experience == "3-5年":
                    title = f"高级{title}工程师"
                elif experience == "5-10年":
                    title = f"{title}专家"
                else:
                    title = f"{title}架构师"
                
                # 生成公司名称
                company_title = self.generate_company_name()
                
                # 生成技能标签
                work_tag = self.generate_skill_tags(keyword)
                
                # 生成公司福利
                company_tags = self.generate_company_welfare()
                
                # 生成公司信息
                company_nature = random.choice(self.company_nature)
                company_status = random.choice(self.company_status)
                company_people = random.choice(self.company_people)
                
                # 生成HR信息
                hr_name = f"HR{random.randint(1, 1000)}"
                hr_work = "招聘专员"
                
                # 生成地址
                address = city
                dist = ""
                
                # 是否为实习
                pratice = 1 if "实习" in title else 0
                
                # 年终奖
                salary_month = f"{random.randint(12, 16)}薪"
                
                # 生成详情链接
                detail_url = f"https://www.zhipin.com/job_detail/{keyword}_{i}.html"
                company_url = f"https://www.zhipin.com/company/{company_title}.html"
                
                # 创建JobInfo对象
                job_info = JobInfo(
                    title=title,
                    address=address,
                    type=keyword,
                    educational=education,
                    workExperience=experience,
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
                
                if self.total_count % 100 == 0:
                    logger.info(f"已生成 {self.total_count} 条数据，成功: {self.success_count}, 失败: {self.failure_count}")
                
            except Exception as e:
                logger.error(f"生成数据时出错: {e}")
                self.failure_count += 1
                self.total_count += 1
                continue
        
        logger.info(f"数据生成完成，总数据: {self.total_count}, 成功: {self.success_count}, 失败: {self.failure_count}")

if __name__ == "__main__":
    # 目标数据量
    target_count = 5000
    
    # 检查当前数据库中的数据量
    current_count = JobInfo.objects.count()
    logger.info(f"数据库中现有职位数据: {current_count} 条")
    
    # 需要生成的数据量
    need_count = max(0, target_count - current_count)
    
    if need_count > 0:
        logger.info(f"需要生成 {need_count} 条数据")
        generator = DataGenerator()
        generator.generate_data(need_count)
    else:
        logger.info("数据库中的数据量已经达到或超过目标值")
    
    # 验证数据是否达到目标
    final_count = JobInfo.objects.count()
    logger.info(f"数据库中最终职位数据: {final_count} 条")
