import re
import math
import os

def process_socme_file(input_filename, output_filename):
    # 定义起始和结束标记
    start_marker = "CALCULATED SOCME BETWEEN TRIPLETS AND SINGLETS"
    end_marker = "CALCULATED REDUCED SOCME BETWEEN TRIPLETS AND SINGLETS"
    
    # 读取文件内容
    with open(input_filename, 'r') as file:
        content = file.read()
    
    # 找到两个标记之间的内容
    start_index = content.find(start_marker)
    end_index = content.find(end_marker)
    
    if start_index == -1 or end_index == -1:
        print("未找到指定的数据区域")
        return
    
    data_section = content[start_index:end_index]
    
    # 使用正则表达式匹配数据行
    pattern = re.compile(r'^\s*(\d+)\s+(\d+)\s+\(\s*([-\d.]+)\s*,\s*([-\d.]+)\)\s+\(\s*([-\d.]+)\s*,\s*([-\d.]+)\)\s+\(\s*([-\d.]+)\s*,\s*([-\d.]+)\)', re.MULTILINE)
    matches = pattern.finditer(data_section)
    
    # 处理每一行数据并筛选 Tn-S1
    results = []
    for match in matches:
        t_state = int(match.group(1))
        s_state = int(match.group(2))
        
        # 只处理 S1 的情况
        if s_state == 1 and 1 <= t_state <= 99:
            # 提取所有6个数值并转换为浮点数
            numbers = [float(match.group(i)) for i in range(3, 9)]
            
            # 计算平方和并开根号
            sqrt_sum = math.sqrt(sum(num**2 for num in numbers))
            
            # 添加到结果列表
            results.append((t_state, sqrt_sum))
    
    # 按 Tn 排序
    results.sort()
    
    # 写入输出文件
    with open(output_filename, 'w') as f:
        for t_state, sqrt_sum in results:
            f.write(f"T{t_state}-S1 = {sqrt_sum:.2f}\n")
    
    print(f"结果已成功导出到 {output_filename}")

# 使用示例
input_filename = 'sample.out'  # 替换为你的输入文件名
output_filename = 'sample.txt'       # 输出文件名

# 检查输入文件是否存在
if not os.path.exists(input_filename):
    print(f"错误：输入文件 '{input_filename}' 不存在！")
    print("当前工作目录:", os.getcwd())
else:
    process_socme_file(input_filename, output_filename)