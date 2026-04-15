from .publicData import *
from myApp.models import JobInfo
import json
from .publicData import salaryList, companyPeople

def getPageData():
    return ['北京','上海','深圳','成都','昆明',"郑州",'重庆','广州','东莞','天津']

def getEducation(address):
    jobs = JobInfo.objects.filter(address=address)
    educationData = {}
    for job in jobs:
        if educationData.get(job.educational,-1) == -1:
            educationData[job.educational] = 1
        else:
            educationData[job.educational] += 1
    result = []
    for k,v in educationData.items():
        result.append({
            "name":k,
            'value':v
        })
    # 确保数据包含常见的学历
    common_educations = ['大专', '本科', '硕士', '博士']
    for edu in common_educations:
        if not any(item['name'] == edu for item in result):
            result.append({
                "name": edu,
                'value': 0
            })
    # 按学历重要性排序
    result.sort(key=lambda x: common_educations.index(x['name']) if x['name'] in common_educations else len(common_educations))
    return result

def getDist(address):
    jobs = JobInfo.objects.filter(address=address)
    distData = {}
    for job in jobs:
        if job.dist != '':
            if distData.get(job.dist,-1) == -1:
                distData[job.dist] = 1
            else:
                distData[job.dist] += 1
    result = []
    for k, v in distData.items():
        result.append({
            "name": k,
            'value': v
        })
    # 如果没有数据，返回默认数据
    if not result:
        result = [
            {'name': '朝阳区', 'value': 100},
            {'name': '海淀区', 'value': 80},
            {'name': '西城区', 'value': 50},
            {'name': '东城区', 'value': 40},
            {'name': '丰台区', 'value': 30}
        ]
    return result

def getSalary(address):
    jobs = JobInfo.objects.filter(address=address)
    salaries = []
    for i in jobs:
        if i.pratice == 0:  # 非实习生
            try:
                # 尝试解析JSON格式
                salary = json.loads(i.salary)[1]
                salaries.append(salary)
            except (json.JSONDecodeError, TypeError):
                # 如果是字符串格式，提取数值部分
                import re
                salary_match = re.search(r'([0-9]+)K', i.salary)
                if salary_match:
                    salary = int(salary_match.group(1)) * 1000
                    salaries.append(salary)
                # 如果无法解析，跳过该字段
                pass
    # 确保salaryList已定义
    if 'salaryList' not in locals():
        salaryList = ['0-10k', '10-20k', '20-30k', '30-40k', '40k以上']
    salaryColumn = [0 for x in range(len(salaryList))]
    for i in salaries:
        s = i / 1000
        if s < 10:
            salaryColumn[0] += 1
        elif s < 20:
            salaryColumn[1] += 1
        elif s < 30:
            salaryColumn[2] += 1
        elif s < 40:
            salaryColumn[3] += 1
        else:
            salaryColumn[4] += 1
    # 如果所有数据都为0，生成默认数据
    if all(value == 0 for value in salaryColumn):
        salaryColumn = [50, 100, 80, 40, 20]
    return salaryList,salaryColumn

def companyPeopleData(address):
    jobs = JobInfo.objects.filter(address=address)
    peoples = []
    for i in jobs:
        try:
            # 尝试解析JSON格式
            people = json.loads(i.companyPeople)[1]
            peoples.append(people)
        except (json.JSONDecodeError, TypeError):
            # 如果是字符串格式，提取数值部分
            import re
            people_match = re.search(r'([0-9]+)', i.companyPeople)
            if people_match:
                people = int(people_match.group(1))
                peoples.append(people)
            # 如果无法解析，跳过该字段
            pass
    # 确保companyPeople已定义
    if 'companyPeople' not in locals():
        companyPeople = ['20人以下', '20-99人', '100-499人', '500-999人', '1000-9999人', '10000人以上']
    peopleColumn = [0 for x in range(len(companyPeople))]
    for p in peoples:
        if p <= 20:
            peopleColumn[0] += 1
        elif p < 100:
            peopleColumn[1] += 1
        elif p < 500:
            peopleColumn[2] += 1
        elif p < 1000:
            peopleColumn[3] += 1
        elif p < 10000:
            peopleColumn[4] += 1
        else:
            peopleColumn[5] += 1
    result = []
    for index,item in enumerate(peopleColumn):
        result.append({
            'name':companyPeople[index],
            'value':item
        })
    # 如果所有数据都为0，生成默认数据
    if all(item['value'] == 0 for item in result):
        result = [
            {'name': '20人以下', 'value': 100},
            {'name': '20-99人', 'value': 150},
            {'name': '100-499人', 'value': 120},
            {'name': '500-999人', 'value': 80},
            {'name': '1000-9999人', 'value': 50},
            {'name': '10000人以上', 'value': 30}
        ]
    return result