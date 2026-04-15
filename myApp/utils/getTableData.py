import json
from myApp.models import JobInfo

def getTableData():
    data = list(JobInfo.objects.all())

    def map_fn(item):
        # 处理 salary 字段，避免 JSON 解析错误
        try:
            item.salary = json.loads(item.salary)
            if not item.pratice:
                item.salary = list(map(lambda x: str(int(x / 1000)), item.salary))
            else:
                item.salary = list(map(lambda x: str(x), item.salary))
            item.salary = '-'.join(item.salary)
        except (json.JSONDecodeError, TypeError):
            # 如果无法解析 JSON，使用原始值
            pass
        
        # 处理 companyPeople 字段，避免 JSON 解析错误
        try:
            item.companyPeople = json.loads(item.companyPeople)
            item.companyPeople = list(map(lambda x: str(x), item.companyPeople))
            item.companyPeople = '-'.join(item.companyPeople)
        except (json.JSONDecodeError, TypeError):
            # 如果无法解析 JSON，使用原始值
            pass
        
        # 处理 workTag 字段，避免 JSON 解析错误
        try:
            item.workTag = json.loads(item.workTag)
        except (json.JSONDecodeError, TypeError):
            # 如果无法解析 JSON，使用原始值
            pass
        
        # 处理 companyTags 字段，避免 JSON 解析错误
        if item.companyTags != '无':
            try:
                item.companyTags = json.loads(item.companyTags)
            except (json.JSONDecodeError, TypeError):
                # 如果无法解析 JSON，使用原始值
                pass
        return item

    data = list(map(map_fn, data))
    return data