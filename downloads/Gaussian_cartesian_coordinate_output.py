import re
import pandas as pd
from pathlib import Path

def parse_atomic_coordinates(file_path, decimal_places=6):
    """
    解析原子坐标文本文件并返回格式化数据
    
    参数:
        file_path: 输入文件路径
        decimal_places: 坐标保留的小数位数（默认6位）
        
    返回:
        pandas.DataFrame: 包含原子坐标数据的DataFrame
    """
    try:
        with open(file_path, 'r') as file:
            lines = file.readlines()
            
        # 验证文件格式
        if not lines[0].strip().isdigit():
            raise ValueError("文件首行应为原子数量")
            
        # 提取原子数据
        atom_data = []
        for line in lines[2:]:  # 跳过前两行
            parts = re.split(r'\s+', line.strip())
            if len(parts) >= 4:
                atom = parts[0]
                try:
                    x = "{0:.{1}f}".format(float(parts[1]), decimal_places)
                    y = "{0:.{1}f}".format(float(parts[2]), decimal_places)
                    z = "{0:.{1}f}".format(float(parts[3]), decimal_places)
                    atom_data.append([atom, x, y, z])
                except (ValueError, IndexError):
                    continue
                    
        if not atom_data:
            raise ValueError("未找到有效的原子坐标数据")
            
        return atom_data
        
    except Exception as e:
        raise RuntimeError(f"解析文件时出错: {str(e)}")

def create_dataframe(atom_data):
    """创建标准格式的DataFrame"""
    df = pd.DataFrame(atom_data, columns=['Atom', 'X', 'Y', 'Z'])
    df.insert(0, 'Number', range(1, len(df) + 1))
    return df[['Number', 'Atom', 'X', 'Y', 'Z']]

def save_to_excel(df, output_file):
    """
    将DataFrame保存为Excel文件
    
    参数:
        df: 要保存的DataFrame
        output_file: 输出文件路径
    """
    try:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with pd.ExcelWriter(output_file) as writer:
            df.to_excel(writer, sheet_name='Sheet1', index=False)
            
        print(f"文件已成功保存到 {output_path.resolve()}")
        
    except PermissionError as e:
        print(f"权限错误：{e}")
        print("建议操作：")
        print("1. 关闭Excel或其他正在使用该文件的程序")
        print(f"2. 检查是否有权写入目录：{output_path.parent}")
        print("3. 尝试使用其他路径")
    except Exception as e:
        print(f"保存失败：{str(e)}")

def get_user_input(prompt, default_value, value_type=float):
    """
    获取用户输入，未输入时返回默认值
    
    参数:
        prompt: 提示信息
        default_value: 默认值
        value_type: 值类型（默认为float）
    """
    while True:
        user_input = input(f"{prompt}（默认={default_value}，直接回车使用默认值）: ").strip()
        if not user_input:
            return default_value
        try:
            return value_type(user_input)
        except ValueError:
            print(f"请输入有效的{value_type.__name__}值")

if __name__ == "__main__":
    # 默认参数
    input_file = 'sample.xyz'
    output_file = 'sample_cartesian_coordinate.xlsx'
    default_decimal = 6
    
    try:
        print("原子坐标转换工具")
        print("="*40)
        
        # 获取用户输入
        decimal_places = get_user_input("请输入坐标小数位数", default_decimal, int)
        
        # 处理数据
        atom_data = parse_atomic_coordinates(input_file, decimal_places)
        df = create_dataframe(atom_data)
        
        # 保存结果
        save_to_excel(df, output_file)
        
    except Exception as e:
        print(f"程序运行出错: {str(e)}")
        print("请检查输入文件格式是否正确")