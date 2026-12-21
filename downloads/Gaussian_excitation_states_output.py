import re
import pandas as pd
from pathlib import Path

def parse_excitation_data(file_path, 
                        oscillator_strength_threshold=0.01,  # 振子强度阈值默认0.01
                        transition_contribution_threshold=5.0):  # 跃迁贡献阈值默认5%
    # 读取文件内容
    with open(file_path, 'r') as file:
        lines = file.readlines()

    # 初始化结果列表
    data = {
        'State': [],
        'Transition': [],
        'Contribution': [],
        'E, nm(eV)': [],
        'o.s.': []
    }

    # 正则表达式匹配每一部分
    state_pattern = re.compile(
        r'#\s*(\d+)\s*([\d.]+)\s*eV\s*([\d.]+)\s*nm\s*f=\s*([\d.]+)\s*Spin multiplicity=\s*(\d+):'
    )
    transition_pattern = re.compile(r'([A-Za-z0-9+-]+)\s*->\s*([A-Za-z0-9+-]+)\s*([\d.]+)%')

    i = 0
    first_state_processed = False  # 标记是否已处理第一个态
    
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith('#'):
            # 解析态信息
            match = state_pattern.match(line)
            if match:
                state_num = int(match.group(1))
                energy = "{:.2f}".format(float(match.group(2)))
                wavelength = match.group(3)
                oscillator_strength = float(match.group(4))
                spin_multiplicity = match.group(5)

                # 检查是否是第一个态或振子强度大于阈值
                if (not first_state_processed) or (oscillator_strength >= oscillator_strength_threshold):
                    # 解析跃迁信息
                    i += 1
                    if i < len(lines):
                        transition_line = lines[i].strip()
                        transitions = []
                        contributions = []
                        for part in transition_line.split(','):
                            part = part.strip()
                            trans_match = transition_pattern.match(part)
                            if trans_match:
                                contribution = float(trans_match.group(3))
                                # 只保留贡献大于阈值的跃迁
                                if contribution >= transition_contribution_threshold:
                                    from_orb = trans_match.group(1).replace('H', 'HOMO').replace('L', 'LUMO').replace('-', '–')
                                    to_orb = trans_match.group(2).replace('H', 'HOMO').replace('L', 'LUMO').replace('-', '–')
                                    contribution_str = f"{contribution}%"
                                    transitions.append(f"{from_orb}→{to_orb}")
                                    contributions.append(contribution_str)

                        # 如果有符合要求的跃迁，则添加到结果中
                        if transitions:
                            for j in range(len(transitions)):
                                data['State'].append(f"S{state_num}" if j == 0 else "")
                                data['Transition'].append(transitions[j])
                                data['Contribution'].append(contributions[j])
                                data['E, nm(eV)'].append(f"{wavelength} ({energy})" if j == 0 else "")
                                data['o.s.'].append(oscillator_strength if j == 0 else "")
                    
                    # 标记第一个态已处理
                    if not first_state_processed:
                        first_state_processed = True
        i += 1

    return pd.DataFrame(data)

def save_to_excel(df, output_file):
    try:
        # 确保目录存在
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 保存Excel文件
        df.to_excel(output_file, index=False, sheet_name='Sheet1')
        print(f"文件已成功保存到 {output_file}")
    except PermissionError as e:
        print(f"权限错误：{e}")
        print("建议操作：")
        print("1. 关闭Excel或其他正在使用该文件的程序")
        print(f"2. 检查是否有权写入目录：{output_path.parent}")
        print("3. 尝试使用其他路径，如桌面目录")
    except Exception as e:
        print(f"保存失败：{e}")

if __name__ == "__main__":
    input_file = 'sample_exc.txt'
    output_file = 'sample_exc_excitation_states_information.xlsx'
    osc_threshold = 0.01  # 振子强度阈值默认0.01
    contrib_threshold = 5.0  # 跃迁贡献阈值默认5%

    # 用户输入振子强度阈值
    user_input_osc = input(f"请输入振子强度阈值（默认值为 {osc_threshold}，S1将始终输出）: ")
    if user_input_osc.strip():
        try:
            osc_threshold = float(user_input_osc)
        except ValueError:
            print("输入无效，使用默认振子强度阈值。")

    # 用户输入跃迁贡献阈值
    user_input_contrib = input(f"请输入跃迁贡献阈值(%)（默认值为 {contrib_threshold}，小于此值的跃迁将被过滤）: ")
    if user_input_contrib.strip():
        try:
            contrib_threshold = float(user_input_contrib)
        except ValueError:
            print("输入无效，使用默认跃迁贡献阈值。")

    df = parse_excitation_data(input_file, osc_threshold, contrib_threshold)
    save_to_excel(df, output_file)