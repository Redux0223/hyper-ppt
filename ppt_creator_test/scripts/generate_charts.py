"""
AI智能会议手机PPT图表生成脚本
生成专业的数据可视化图表
"""

import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 创建输出目录
output_dir = r"F:\sortings\other works\internship\ppt\React\module_latest\ppt_creator_test\output\assets"
os.makedirs(output_dir, exist_ok=True)

# 配色方案
COLORS = {
    'primary': '#2563EB',
    'secondary': '#60A5FA',
    'accent': '#DC2626',
    'success': '#10B981',
    'warning': '#F59E0B',
    'gray': '#6B7280',
    'dark': '#1F2937',
    'light': '#F3F4F6'
}

def save_chart(fig, filename):
    filepath = os.path.join(output_dir, filename)
    fig.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white', edgecolor='none')
    plt.close(fig)
    print(f"Created: {filepath}")

# 图表1：会议时间分配图
def create_meeting_time_chart():
    fig, ax = plt.subplots(figsize=(10, 6))

    categories = ['有效讨论', '无效等待', '重复汇报', '会后整理', '其他']
    values = [31, 25, 17, 19, 8]
    colors = [COLORS['success'], COLORS['accent'], COLORS['warning'], COLORS['gray'], COLORS['light']]

    bars = ax.barh(categories, values, color=colors, height=0.6)

    ax.set_xlabel('占比 (%)', fontsize=12)
    ax.set_title('知识工作者会议时间分配', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlim(0, 40)

    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                f'{val}%', va='center', fontsize=11, fontweight='bold')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    save_chart(fig, 'meeting_time_chart.png')

# 图表2：转写准确率对比
def create_transcription_accuracy_chart():
    fig, ax = plt.subplots(figsize=(10, 6))

    products = ['传统语音转写', '通用AI助手', '专业转写软件', 'AI智能会议手机']
    accuracy = [72, 85, 91, 99.2]
    colors = [COLORS['gray'], COLORS['secondary'], COLORS['primary'], COLORS['success']]

    bars = ax.bar(products, accuracy, color=colors, width=0.6)

    ax.set_ylabel('准确率 (%)', fontsize=12)
    ax.set_title('语音转写准确率对比', fontsize=16, fontweight='bold', pad=20)
    ax.set_ylim(0, 110)

    for bar, val in zip(bars, accuracy):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                f'{val}%', ha='center', fontsize=12, fontweight='bold')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.xticks(rotation=15, ha='right')

    save_chart(fig, 'transcription_accuracy.png')

# 图表3：产品定位矩阵
def create_positioning_matrix():
    fig, ax = plt.subplots(figsize=(10, 8))

    products = ['通用手机+App', '专业录音设备', '会议室系统', 'AI智能会议手机']
    x = [0.5, 0.7, 0.4, 0.9]  # AI能力
    y = [0.8, 0.4, 0.2, 0.9]  # 便携性
    sizes = [200, 250, 300, 500]
    colors = [COLORS['gray'], COLORS['secondary'], COLORS['warning'], COLORS['primary']]

    scatter = ax.scatter(x, y, s=sizes, c=colors, alpha=0.7, edgecolors='white', linewidths=2)

    for i, txt in enumerate(products):
        ax.annotate(txt, (x[i], y[i]), fontsize=11, ha='center', va='bottom',
                   xytext=(0, 15), textcoords='offset points', fontweight='bold')

    ax.set_xlabel('AI能力', fontsize=12)
    ax.set_ylabel('便携性', fontsize=12)
    ax.set_title('产品定位矩阵', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlim(0, 1.1)
    ax.set_ylim(0, 1.1)

    ax.axhline(y=0.5, color=COLORS['light'], linestyle='--', linewidth=1)
    ax.axvline(x=0.5, color=COLORS['light'], linestyle='--', linewidth=1)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    save_chart(fig, 'positioning_matrix.png')

# 图表4：AI摘要流程图
def create_ai_summary_flow():
    fig, ax = plt.subplots(figsize=(12, 5))

    # 流程节点
    steps = ['会议录音', 'AI转写', '语义分析', '结构化输出']
    outputs = ['音频数据', '文字记录', '关键信息', '会议纪要']

    # 绘制流程
    for i, (step, output) in enumerate(zip(steps, outputs)):
        x = i * 3
        # 主节点
        circle = plt.Circle((x, 0.5), 0.4, color=COLORS['primary'], alpha=0.9)
        ax.add_patch(circle)
        ax.text(x, 0.5, str(i+1), ha='center', va='center', fontsize=16,
                color='white', fontweight='bold')

        # 标签
        ax.text(x, 1.2, step, ha='center', va='center', fontsize=12, fontweight='bold')
        ax.text(x, -0.2, output, ha='center', va='center', fontsize=10, color=COLORS['gray'])

        # 箭头
        if i < len(steps) - 1:
            ax.annotate('', xy=(x+2.3, 0.5), xytext=(x+0.7, 0.5),
                       arrowprops=dict(arrowstyle='->', color=COLORS['secondary'], lw=2))

    ax.set_xlim(-1, 10)
    ax.set_ylim(-0.8, 1.8)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('AI智能摘要处理流程', fontsize=16, fontweight='bold', pad=20)

    save_chart(fig, 'ai_summary_flow.png')

# 图表5：生态集成图
def create_ecosystem_integration():
    fig, ax = plt.subplots(figsize=(10, 8))

    # 中心节点
    center = plt.Circle((0.5, 0.5), 0.15, color=COLORS['primary'], alpha=0.9)
    ax.add_patch(center)
    ax.text(0.5, 0.5, 'AI会议\n手机', ha='center', va='center',
            fontsize=11, color='white', fontweight='bold')

    # 周边节点
    categories = [
        ('企业通讯', ['钉钉', '飞书', '企微']),
        ('办公套件', ['M365', 'Google', 'WPS']),
        ('项目管理', ['Jira', 'Notion', 'Asana']),
        ('云存储', ['阿里云', '腾讯云', 'AWS']),
        ('CRM', ['Salesforce', '纷享销客', 'HubSpot'])
    ]

    angles = np.linspace(0, 2*np.pi, len(categories), endpoint=False)
    radius = 0.35

    for i, ((cat, items), angle) in enumerate(zip(categories, angles)):
        x = 0.5 + radius * np.cos(angle)
        y = 0.5 + radius * np.sin(angle)

        # 类别节点
        circle = plt.Circle((x, y), 0.08, color=COLORS['secondary'], alpha=0.8)
        ax.add_patch(circle)
        ax.text(x, y, cat[:4], ha='center', va='center', fontsize=9,
                color='white', fontweight='bold')

        # 连接线
        ax.plot([0.5, x], [0.5, y], color=COLORS['light'], linewidth=2, zorder=0)

        # 子项
        sub_text = '\n'.join(items)
        text_x = 0.5 + (radius + 0.15) * np.cos(angle)
        text_y = 0.5 + (radius + 0.15) * np.sin(angle)
        ax.text(text_x, text_y, sub_text, ha='center', va='center',
                fontsize=8, color=COLORS['gray'])

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('生态集成全景图', fontsize=16, fontweight='bold', pad=20)

    save_chart(fig, 'ecosystem_integration.png')

# 图表6：技术架构图
def create_tech_architecture():
    fig, ax = plt.subplots(figsize=(12, 8))

    # 三层架构
    layers = [
        ('云端智能层', ['大语言模型', '翻译引擎', '知识图谱'], 0.75, COLORS['primary']),
        ('边缘网关层', ['数据网关', '本地化部署', '脱敏处理'], 0.45, COLORS['secondary']),
        ('端侧处理层', ['NPU芯片', '本地降噪', '离线转写'], 0.15, COLORS['success'])
    ]

    for layer_name, components, y, color in layers:
        # 层背景
        rect = plt.Rectangle((0.1, y-0.1), 0.8, 0.2,
                             facecolor=color, alpha=0.2, edgecolor=color, linewidth=2)
        ax.add_patch(rect)

        # 层标题
        ax.text(0.05, y, layer_name, ha='right', va='center',
                fontsize=12, fontweight='bold', rotation=90)

        # 组件
        for i, comp in enumerate(components):
            x = 0.25 + i * 0.25
            box = plt.Rectangle((x-0.08, y-0.05), 0.16, 0.1,
                               facecolor=color, alpha=0.8, edgecolor='white', linewidth=1)
            ax.add_patch(box)
            ax.text(x, y, comp, ha='center', va='center',
                   fontsize=9, color='white', fontweight='bold')

    # 连接箭头
    for y1, y2 in [(0.65, 0.55), (0.35, 0.25)]:
        ax.annotate('', xy=(0.5, y2), xytext=(0.5, y1),
                   arrowprops=dict(arrowstyle='<->', color=COLORS['gray'], lw=2))

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    ax.set_title('端云协同技术架构', fontsize=16, fontweight='bold', pad=20)

    save_chart(fig, 'tech_architecture.png')

# 图表7：ROI对比图
def create_roi_comparison():
    fig, ax = plt.subplots(figsize=(10, 6))

    categories = ['会议时间', '翻译成本', '信息查找', '决议执行']
    before = [100, 100, 100, 43]
    after = [53, 15, 25, 78]

    x = np.arange(len(categories))
    width = 0.35

    bars1 = ax.bar(x - width/2, before, width, label='使用前', color=COLORS['gray'], alpha=0.7)
    bars2 = ax.bar(x + width/2, after, width, label='使用后', color=COLORS['success'], alpha=0.9)

    ax.set_ylabel('指标值', fontsize=12)
    ax.set_title('使用AI智能会议手机前后对比', fontsize=16, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.legend()

    # 添加改善箭头
    for i, (b, a) in enumerate(zip(before, after)):
        if a < b:
            improvement = f'-{int((b-a)/b*100)}%'
            color = COLORS['success']
        else:
            improvement = f'+{int((a-b)/b*100)}%'
            color = COLORS['primary']
        ax.annotate(improvement, xy=(i, max(b, a) + 5), ha='center',
                   fontsize=10, fontweight='bold', color=color)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_ylim(0, 130)

    save_chart(fig, 'roi_comparison.png')

# 图表8：投资回报分析
def create_payback_analysis():
    fig, ax = plt.subplots(figsize=(10, 6))

    months = range(1, 13)
    cumulative_cost = [397000] * 12  # 固定成本线
    cumulative_benefit = [i * 81667 for i in months]  # 月度收益累计

    ax.plot(months, cumulative_cost, 'r--', linewidth=2, label='投入成本')
    ax.fill_between(months, cumulative_benefit, alpha=0.3, color=COLORS['success'])
    ax.plot(months, cumulative_benefit, color=COLORS['success'], linewidth=3, label='累计收益')

    # 交叉点
    ax.axvline(x=5.8, color=COLORS['warning'], linestyle=':', linewidth=2)
    ax.plot(5.8, 397000, 'o', markersize=12, color=COLORS['warning'])
    ax.annotate('投资回收点\n5.8个月', xy=(5.8, 397000), xytext=(7.5, 350000),
               fontsize=11, fontweight='bold',
               arrowprops=dict(arrowstyle='->', color=COLORS['dark']))

    ax.set_xlabel('月份', fontsize=12)
    ax.set_ylabel('金额 (¥)', fontsize=12)
    ax.set_title('投资回报分析 (100人企业)', fontsize=16, fontweight='bold', pad=20)
    ax.legend(loc='upper left')
    ax.set_xlim(1, 12)
    ax.set_ylim(0, 1000000)

    # 格式化Y轴
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x/10000:.0f}万'))

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    save_chart(fig, 'payback_analysis.png')

# 图表9：产品路线图
def create_roadmap_timeline():
    fig, ax = plt.subplots(figsize=(12, 6))

    milestones = [
        ('V1.0', '2024 Q2', '基础转写\n8语言翻译'),
        ('V1.5', '2024 Q3', 'AI摘要\n知识库'),
        ('V2.0', '2024 Q4', '32语言\n生态集成'),
        ('V2.5', '2025 Q1', '会议智能\n助手'),
        ('V3.0', '2025 Q3', '多模态\n理解')
    ]

    # 时间轴
    ax.plot([0, 10], [0.5, 0.5], color=COLORS['primary'], linewidth=4)

    for i, (version, time, desc) in enumerate(milestones):
        x = i * 2.2 + 0.5

        # 节点
        circle = plt.Circle((x, 0.5), 0.15, color=COLORS['primary'], zorder=10)
        ax.add_patch(circle)
        ax.text(x, 0.5, version, ha='center', va='center',
                fontsize=10, color='white', fontweight='bold', zorder=11)

        # 时间标签
        ax.text(x, 0.25, time, ha='center', va='center',
                fontsize=10, color=COLORS['dark'], fontweight='bold')

        # 描述
        y_offset = 0.85 if i % 2 == 0 else 0.15
        ax.text(x, y_offset, desc, ha='center', va='center',
                fontsize=9, color=COLORS['gray'],
                bbox=dict(boxstyle='round,pad=0.3', facecolor=COLORS['light'], edgecolor='none'))

        # 连接线
        line_y = (0.65, y_offset - 0.1) if i % 2 == 0 else (0.35, y_offset + 0.15)
        ax.plot([x, x], line_y, color=COLORS['secondary'], linewidth=1, linestyle='--')

    ax.set_xlim(-0.5, 11)
    ax.set_ylim(0, 1)
    ax.axis('off')
    ax.set_title('产品演进路线图 2024-2025', fontsize=16, fontweight='bold', pad=20)

    save_chart(fig, 'roadmap_timeline.png')

# 执行所有图表生成
if __name__ == '__main__':
    print("开始生成图表...")

    create_meeting_time_chart()
    create_transcription_accuracy_chart()
    create_positioning_matrix()
    create_ai_summary_flow()
    create_ecosystem_integration()
    create_tech_architecture()
    create_roi_comparison()
    create_payback_analysis()
    create_roadmap_timeline()

    print("\n所有图表生成完成！")
