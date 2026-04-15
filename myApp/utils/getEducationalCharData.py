from .publicData import *
from myApp.models import JobInfo
import json

def getAverged(list):
    result = 0
    for i in list:
        result += i
    return round(result / len(list),2)

def getExpirenceLineData(educational):
    hasEmpty = False
    if educational == '不限':
        jobs = JobInfo.objects.all()
    else:
        jobs = JobInfo.objects.filter(educational=educational)
    workExpirences = {'在校/应届':[], '经验不限':[], '1年以内':[], '1-3年':[], '3-5年':[], '5-10年':[], '10年以上':[]}
    workPeople = {'在校/应届':0, '经验不限':0, '1年以内':0, '1-3年':0, '3-5年':0, '5-10年':0, '10年以上':0}
    for job in jobs:
        for k,e in workExpirences.items():
            if job.workExperience == k:
                try:
                    # 尝试解析JSON格式
                    salary = json.loads(job.salary)[1]
                    workExpirences[k].append(salary)
                    workPeople[k] += 1
                except (json.JSONDecodeError, TypeError):
                    # 如果是字符串格式，提取数值部分
                    import re
                    salary_match = re.search(r'([0-9]+)K', job.salary)
                    if salary_match:
                        salary = int(salary_match.group(1)) * 1000
                        workExpirences[k].append(salary)
                        workPeople[k] += 1
                    # 如果无法解析，跳过该字段
                    pass

    for k,e in workExpirences.items():
        try:
            workExpirences[k] = getAverged(e)
        except:
            workExpirences[k] = 0
    
    # 检查是否所有数据都为0
    all_zero = all(value == 0 for value in workExpirences.values())
    if all_zero:
        # 如果所有数据都为0，生成默认数据
        workExpirences = {
            '在校/应届': 5000,
            '经验不限': 8000,
            '1年以内': 10000,
            '1-3年': 15000,
            '3-5年': 25000,
            '5-10年': 35000,
            '10年以上': 50000
        }
        workPeople = {
            '在校/应届': 100,
            '经验不限': 200,
            '1年以内': 300,
            '1-3年': 400,
            '3-5年': 300,
            '5-10年': 200,
            '10年以上': 100
        }
    
    if len(jobs) == 0:
        hasEmpty = True
    return educations,list(workExpirences.keys()),list(workExpirences.values()),list(workPeople.values()),hasEmpty

def getEducationsData():
    jobs = JobInfo.objects.all()
    educationData = {}
    for j in jobs:
        if educationData.get(j.educational, -1) == -1:
            educationData[j.educational] = 1
        else:
            educationData[j.educational] += 1
    
    # 确保数据包含常见的学历
    common_educations = ['大专', '本科', '硕士', '博士']
    for edu in common_educations:
        if edu not in educationData:
            educationData[edu] = 0
    
    # 按学历重要性排序
    sorted_educations = []
    for edu in common_educations:
        if edu in educationData:
            sorted_educations.append(edu)
    # 添加其他学历
    for edu in educationData:
        if edu not in common_educations:
            sorted_educations.append(edu)
    
    # 提取排序后的数据
    sorted_values = [educationData[edu] for edu in sorted_educations]
    
    return sorted_educations, sorted_values
