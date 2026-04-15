print("开始导入大量数据到数据库...")

import os
import sys
import csv

# 设置Django环境
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'boss直聘数据可视化分析.settings')

try:
    import django
    django.setup()
    from myApp.models import JobInfo
    print("Django环境设置成功")
except Exception as e:
    print(f"Django环境设置失败: {e}")
    exit()

# 检查temp_large.csv文件是否存在
input_file = './temp_large.csv'
if not os.path.exists(input_file):
    print(f"{input_file}文件不存在，请先运行generate_more_data.py生成数据")
    exit()

# 读取数据
print(f"读取{input_file}文件...")
rows = []
with open(input_file, 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)  # 读取表头
    rows = list(reader)

print(f"读取到 {len(rows)} 条数据")

# 导入数据到数据库
print("开始导入数据到数据库...")
success_count = 0
error_count = 0

for i, row in enumerate(rows):
    try:
        # 确保数据长度正确
        if len(row) < 20:
            print(f"第{i+1}条数据长度不足，跳过")
            error_count += 1
            continue
        
        # 打印当前行的字段，以便调试
        # print(f"Row {i+1}: {row}")
        
        # 确保正确的字段索引
        try:
            pratice_value = int(row[11])
        except ValueError:
            # 如果转换失败，默认值为0
            pratice_value = 0
            print(f"第{i+1}条数据的pratice字段转换失败，使用默认值0")
        
        job_info = JobInfo(
            title=row[0],
            address=row[1],
            type=row[2],
            educational=row[3],
            workExperience=row[4],
            workTag=row[5],
            salary=row[6],
            salaryMonth=row[7],
            companyTags=row[8],
            hrWork=row[9],
            hrName=row[10],
            pratice=pratice_value,
            companyTitle=row[12],
            companyAvatar=row[13],
            companyNature=row[14],
            companyStatus=row[15],
            companyPeople=row[16],
            detailUrl=row[17],
            companyUrl=row[18],
            dist=row[19]
        )
        job_info.save()
        success_count += 1
        
        # 每100条数据打印一次进度
        if (i + 1) % 100 == 0:
            print(f"已导入 {i + 1} 条数据，成功: {success_count}, 失败: {error_count}")
    except Exception as e:
        print(f"导入第{i+1}条数据时出错: {e}")
        error_count += 1
        continue

print("数据导入完成！")
print(f"成功导入: {success_count} 条")
print(f"失败导入: {error_count} 条")
print(f"总数据: {len(rows)} 条")