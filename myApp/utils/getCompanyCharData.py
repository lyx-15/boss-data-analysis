from myApp.models import JobInfo
import json
from .publicData import *

def getPageData():
    jobs = JobInfo.objects.all()
    typesData = []
    for i in jobs:
        typesData.append(i.type)
    return list(set(typesData))


def getCompanyBar(type):
    if type == 'all':
        jobs = JobInfo.objects.all()
    else:
        jobs = JobInfo.objects.filter(type=type)
    natureData = {}
    for i in jobs:
        if natureData.get(i.companyNature, -1) == -1:
            natureData[i.companyNature] = 1
        else:
            natureData[i.companyNature] += 1
    return list(natureData.keys())[:30], list(natureData.values())[:30]


def getCompanyPie(type):
    if type == 'all':
        jobs = JobInfo.objects.all()
    else:
        jobs = JobInfo.objects.filter(type=type)
    addressData = {}
    for i in jobs:
        if addressData.get(i.address, -1) == -1:
            addressData[i.address] = 1
        else:
            addressData[i.address] += 1
    result = []
    for key, valye in addressData.items():
        result.append({
            'name': key,
            'value': valye
        })
    return result[:80]


def getCompanPeople(type):
    if type == 'all':
        jobs = JobInfo.objects.all()
    else:
        jobs = JobInfo.objects.filter(type=type)

    def map_fn(item):
        try:
            # 尝试解析JSON格式
            item.companyPeople = json.loads(item.companyPeople)[1]
        except (json.JSONDecodeError, TypeError):
            # 如果是字符串格式，提取数值部分
            import re
            people_match = re.search(r'([0-9]+)', item.companyPeople)
            if people_match:
                item.companyPeople = int(people_match.group(1))
            else:
                # 如果无法解析，使用默认值 0
                item.companyPeople = 0
        return item

    jobs = list(map(map_fn, jobs))
    data = [0 for x in range(6)]
    for i in jobs:
        p = i.companyPeople
        if p <= 20:
            data[0] += 1
        elif p <= 100:
            data[1] += 1
        elif p <= 500:
            data[2] += 1
        elif p <= 1000:
            data[3] += 1
        elif p < 10000:
            data[4] += 1
        else:
            data[5] += 1
    # 定义companyPeople列表
    companyPeople = ['20人以下', '20-99人', '100-499人', '500-999人', '1000-9999人', '10000人以上']
    return companyPeople,data
