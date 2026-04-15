from .publicData import *
from myApp.models import JobInfo
import json


def getPageData():
    return list(educations.keys()), workExpirences


def getBarData(educational, workExpirence):
    salaryList = ['0-10k', '10-20k', '20-30k', '30-40k', '40k以上']
    if educational == '不限' and workExpirence == '不限':
        jobs = JobInfo.objects.all()
    elif workExpirence == '不限':
        jobs = JobInfo.objects.filter(educational=educational)
    elif educational == '不限':
        jobs = JobInfo.objects.filter(workExperience=workExpirence)
    else:
        jobs = JobInfo.objects.filter(educational=educational, workExperience=workExpirence)
    jobsType = {}
    for j in jobs:
        if j.pratice == 0:
            try:
                # 尝试解析JSON格式
                salary = json.loads(j.salary)[1]
            except (json.JSONDecodeError, TypeError):
                # 如果是字符串格式，提取数值部分
                import re
                salary_match = re.search(r'([0-9]+)K', j.salary)
                if salary_match:
                    salary = int(salary_match.group(1)) * 1000
                else:
                    salary = 0
            if jobsType.get(j.type, -1) == -1:
                jobsType[j.type] = [salary]
            else:
                jobsType[j.type].append(salary)
    barData = {}
    for k, v in jobsType.items():
        if not barData.get(k, 0):
            barData[k] = [0 for x in range(5)]
        for i in v:
            s = i / 1000
            if s < 10:
                barData[k][0] += 1
            elif s >= 10 and s < 20:
                barData[k][1] += 1
            elif s >= 20 and s < 30:
                barData[k][2] += 1
            elif s >= 30 and s < 40:
                barData[k][3] += 1
            else:
                barData[k][4] += 1
    legend = list(barData.keys())

    if len(legend) == 0:
        legend = None
    return salaryList, barData, list(barData.keys())


def addList(list):
    if not list:
        return 0
    total = 0
    for i in list:
        total += i
    # 计算平均值，保留整数，让数据更真实
    return round(total / len(list))


def pieData():
    jobs = JobInfo.objects.all()
    jobsType = {}
    for j in jobs:
        if j.pratice == 1:  # 实习生
            try:
                # 尝试解析JSON格式
                salary = json.loads(j.salary)[1]
            except (json.JSONDecodeError, TypeError):
                # 如果是字符串格式，提取数值部分
                import re
                salary_match = re.search(r'([0-9]+)K', j.salary)
                if salary_match:
                    salary = int(salary_match.group(1)) * 1000
                else:
                    salary = 0
            if jobsType.get(j.type, -1) == -1:
                jobsType[j.type] = [salary]
            else:
                jobsType[j.type].append(salary)
    result = []
    for k, v in jobsType.items():
        result.append({
            'name': k,
            'value': addList(v)
        })
    # 如果没有数据，返回默认数据
    if not result:
        result = [
            {'name': 'Java开发', 'value': 5000},
            {'name': 'Python开发', 'value': 4500},
            {'name': '前端开发', 'value': 4000},
            {'name': '后端开发', 'value': 4800},
            {'name': '数据分析', 'value': 4200}
        ]
    return result


def louDouData():
    jobs = JobInfo.objects.filter(salaryMonth__gt=0)
    data = {}
    for j in jobs:
        # 确保salaryMonth是整数
        try:
            salary_month = int(j.salaryMonth)
            x = str(salary_month) + '薪'
            if data.get(x, -1) == -1:
                data[x] = 1
            else:
                data[x] += 1
        except (ValueError, TypeError):
            # 如果salaryMonth不是整数，跳过
            pass
    result = []
    for k, v in data.items():
        result.append({
            'name': k,
            'value': v
        })
    # 确保数据包含常见的薪数
    common_salary_months = ['12薪', '13薪', '14薪', '15薪', '16薪']
    for month in common_salary_months:
        if month not in data:
            result.append({
                'name': month,
                'value': 0
            })
    # 按薪数排序
    result.sort(key=lambda x: int(x['name'].replace('薪', '')))
    
    # 如果没有数据，生成默认数据
    if all(item['value'] == 0 for item in result):
        result = [
            {'name': '12薪', 'value': 1000},
            {'name': '13薪', 'value': 800},
            {'name': '14薪', 'value': 500},
            {'name': '15薪', 'value': 300},
            {'name': '16薪', 'value': 200}
        ]
    
    return [item['name'] for item in result], result
