print("开始生成更多数据...")

import os
import csv
import random

# 检查temp.csv文件是否存在
if not os.path.exists('./temp.csv'):
    print("temp.csv文件不存在，请先运行爬虫脚本生成初始数据")
    exit()

# 读取现有数据
print("读取现有数据...")
rows = []
with open('./temp.csv', 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    headers = next(reader)  # 读取表头
    rows = list(reader)

print(f"现有数据条数: {len(rows)}")

# 生成更多数据
print("生成更多数据...")
new_rows = []

# 复制现有数据多次，每次修改一些字段
for i in range(500):  # 复制500次，生成更多数据
    for row in rows:
        new_row = row.copy()
        
        # 修改一些字段，使数据看起来不同
        # 修改职位名称
        new_row[0] = f"{row[0]} - 副本{i+1}"
        
        # 随机修改薪资
        if row[6]:
            salary = row[6].strip('[]').split(', ')
            if len(salary) == 2:
                try:
                    min_salary = int(salary[0])
                    max_salary = int(salary[1])
                    # 随机调整薪资
                    min_salary = int(min_salary * (0.8 + random.random() * 0.4))
                    max_salary = int(max_salary * (0.8 + random.random() * 0.4))
                    new_row[6] = f"[{min_salary}, {max_salary}]"
                except:
                    pass
        
        # 随机修改地址
        cities = ["北京", "上海", "深圳", "广州", "杭州", "成都", "武汉", "西安", "南京", "重庆"]
        new_row[1] = random.choice(cities)
        
        new_rows.append(new_row)

# 合并原始数据和新数据
total_rows = rows + new_rows
print(f"生成后数据条数: {len(total_rows)}")

# 保存到新文件
output_file = './temp_large.csv'
print(f"保存数据到 {output_file}...")
with open(output_file, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(total_rows)

print("数据生成完成！")
print(f"原始数据: {len(rows)} 条")
print(f"生成数据: {len(new_rows)} 条")
print(f"总数据: {len(total_rows)} 条")

# 提示如何导入数据
print("\n要导入这些数据到数据库，请运行:")
print("python import_existing_data.py")
