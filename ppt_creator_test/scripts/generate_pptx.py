"""
AI智能会议手机PPT - PPTX生成脚本
使用python-pptx创建专业演示文稿
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsmap
from pptx.oxml import parse_xml
import os

# 输出路径
output_dir = r"F:\sortings\other works\internship\ppt\React\module_latest\ppt_creator_test\output"
assets_dir = os.path.join(output_dir, "assets")

# 颜色定义
COLORS = {
    'primary': RGBColor(37, 99, 235),      # #2563EB
    'secondary': RGBColor(96, 165, 250),   # #60A5FA
    'accent': RGBColor(220, 38, 38),       # #DC2626
    'success': RGBColor(16, 185, 129),     # #10B981
    'warning': RGBColor(245, 158, 11),     # #F59E0B
    'dark': RGBColor(31, 41, 55),          # #1F2937
    'gray': RGBColor(107, 114, 128),       # #6B7280
    'light': RGBColor(243, 244, 246),      # #F3F4F6
    'white': RGBColor(255, 255, 255),
    'dark_bg': RGBColor(15, 23, 42),       # #0F172A
}

def set_slide_background(slide, color):
    """设置幻灯片背景色"""
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_title_slide(prs, title, subtitle, bg_color=None):
    """添加标题幻灯片"""
    slide_layout = prs.slide_layouts[6]  # 空白布局
    slide = prs.slides.add_slide(slide_layout)

    if bg_color:
        set_slide_background(slide, bg_color)

    # 标题
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1.5))
    title_frame = title_box.text_frame
    title_para = title_frame.paragraphs[0]
    title_para.text = title
    title_para.font.size = Pt(54)
    title_para.font.bold = True
    title_para.font.color.rgb = COLORS['white'] if bg_color == COLORS['dark_bg'] else COLORS['dark']
    title_para.alignment = PP_ALIGN.CENTER

    # 副标题
    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.2), Inches(9), Inches(1))
        sub_frame = sub_box.text_frame
        sub_para = sub_frame.paragraphs[0]
        sub_para.text = subtitle
        sub_para.font.size = Pt(24)
        sub_para.font.color.rgb = COLORS['secondary'] if bg_color == COLORS['dark_bg'] else COLORS['primary']
        sub_para.alignment = PP_ALIGN.CENTER

    return slide

def add_content_slide(prs, title, bullets=None, image_path=None, table_data=None):
    """添加内容幻灯片"""
    slide_layout = prs.slide_layouts[6]  # 空白布局
    slide = prs.slides.add_slide(slide_layout)

    # 标题
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.8))
    title_frame = title_box.text_frame
    title_para = title_frame.paragraphs[0]
    title_para.text = title
    title_para.font.size = Pt(32)
    title_para.font.bold = True
    title_para.font.color.rgb = COLORS['dark']

    # 装饰线
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.25), Inches(2), Pt(4))
    line.fill.solid()
    line.fill.fore_color.rgb = COLORS['primary']
    line.line.fill.background()

    content_top = 1.5

    # 图片（如果有）
    if image_path and os.path.exists(image_path):
        try:
            pic = slide.shapes.add_picture(image_path, Inches(5), Inches(content_top), width=Inches(4.5))
            content_width = 4.3
        except:
            content_width = 9
    else:
        content_width = 9

    # 要点列表
    if bullets:
        bullet_box = slide.shapes.add_textbox(Inches(0.5), Inches(content_top), Inches(content_width), Inches(4))
        bullet_frame = bullet_box.text_frame
        bullet_frame.word_wrap = True

        for i, bullet in enumerate(bullets):
            if i == 0:
                p = bullet_frame.paragraphs[0]
            else:
                p = bullet_frame.add_paragraph()
            p.text = f"• {bullet}"
            p.font.size = Pt(18)
            p.font.color.rgb = COLORS['dark']
            p.space_after = Pt(12)

    # 表格（如果有）
    if table_data:
        rows = len(table_data)
        cols = len(table_data[0]) if table_data else 0
        if rows > 0 and cols > 0:
            table = slide.shapes.add_table(rows, cols, Inches(0.5), Inches(content_top), Inches(9), Inches(0.4 * rows)).table

            for i, row_data in enumerate(table_data):
                for j, cell_data in enumerate(row_data):
                    cell = table.cell(i, j)
                    cell.text = str(cell_data)
                    cell.text_frame.paragraphs[0].font.size = Pt(14)
                    if i == 0:
                        cell.text_frame.paragraphs[0].font.bold = True
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = COLORS['primary']
                        cell.text_frame.paragraphs[0].font.color.rgb = COLORS['white']

    return slide

def add_section_slide(prs, chapter_num, chapter_title, bg_color=None):
    """添加章节过渡幻灯片"""
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)

    if bg_color:
        set_slide_background(slide, bg_color)

    # 章节编号
    num_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.2), Inches(9), Inches(0.8))
    num_frame = num_box.text_frame
    num_para = num_frame.paragraphs[0]
    num_para.text = f"第{chapter_num}章"
    num_para.font.size = Pt(24)
    num_para.font.color.rgb = COLORS['primary']
    num_para.alignment = PP_ALIGN.CENTER

    # 章节标题
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(3), Inches(9), Inches(1))
    title_frame = title_box.text_frame
    title_para = title_frame.paragraphs[0]
    title_para.text = chapter_title
    title_para.font.size = Pt(40)
    title_para.font.bold = True
    title_para.font.color.rgb = COLORS['dark']
    title_para.alignment = PP_ALIGN.CENTER

    return slide

def add_chart_slide(prs, title, chart_path, description=None):
    """添加图表幻灯片"""
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)

    # 标题
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(9), Inches(0.8))
    title_frame = title_box.text_frame
    title_para = title_frame.paragraphs[0]
    title_para.text = title
    title_para.font.size = Pt(32)
    title_para.font.bold = True
    title_para.font.color.rgb = COLORS['dark']

    # 装饰线
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(1.25), Inches(2), Pt(4))
    line.fill.solid()
    line.fill.fore_color.rgb = COLORS['primary']
    line.line.fill.background()

    # 图表
    if os.path.exists(chart_path):
        try:
            slide.shapes.add_picture(chart_path, Inches(0.5), Inches(1.5), width=Inches(9))
        except Exception as e:
            print(f"Warning: Could not add chart {chart_path}: {e}")

    # 描述
    if description:
        desc_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(9), Inches(0.5))
        desc_frame = desc_box.text_frame
        desc_para = desc_frame.paragraphs[0]
        desc_para.text = description
        desc_para.font.size = Pt(14)
        desc_para.font.color.rgb = COLORS['gray']
        desc_para.alignment = PP_ALIGN.CENTER

    return slide

def add_cta_slide(prs, title, steps, contact_info):
    """添加行动号召幻灯片"""
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
    set_slide_background(slide, COLORS['primary'])

    # 标题
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.8), Inches(9), Inches(1))
    title_frame = title_box.text_frame
    title_para = title_frame.paragraphs[0]
    title_para.text = title
    title_para.font.size = Pt(40)
    title_para.font.bold = True
    title_para.font.color.rgb = COLORS['white']
    title_para.alignment = PP_ALIGN.CENTER

    # 步骤
    steps_box = slide.shapes.add_textbox(Inches(1), Inches(2.2), Inches(8), Inches(2.5))
    steps_frame = steps_box.text_frame

    for i, (step, action, time) in enumerate(steps):
        if i == 0:
            p = steps_frame.paragraphs[0]
        else:
            p = steps_frame.add_paragraph()
        p.text = f"{step}  {action}  →  {time}"
        p.font.size = Pt(22)
        p.font.color.rgb = COLORS['white']
        p.space_after = Pt(20)
        p.alignment = PP_ALIGN.CENTER

    # 联系方式
    contact_box = slide.shapes.add_textbox(Inches(1), Inches(5.2), Inches(8), Inches(1.5))
    contact_frame = contact_box.text_frame
    for i, info in enumerate(contact_info):
        if i == 0:
            p = contact_frame.paragraphs[0]
        else:
            p = contact_frame.add_paragraph()
        p.text = info
        p.font.size = Pt(18)
        p.font.color.rgb = COLORS['white']
        p.alignment = PP_ALIGN.CENTER

    return slide

def create_presentation():
    """创建完整的PPT演示文稿"""
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # 幻灯片1：封面
    add_title_slide(prs, "AI智能会议手机",
                   "为企业打造的下一代智能会议解决方案\n让每一次会议都创造价值",
                   COLORS['dark_bg'])

    # 幻灯片2：目录
    add_content_slide(prs, "目录", bullets=[
        "市场洞察 - 企业会议效率困境",
        "产品定位 - AI智能会议手机的核心价值",
        "功能详解 - 六大AI核心能力",
        "技术架构 - 端云协同的智能引擎",
        "商业价值 - 投资回报与效率提升",
        "客户案例 - 标杆企业实践",
        "产品路线 - 未来演进计划",
        "行动号召 - 立即开启智能会议之旅"
    ])

    # 第一章：市场洞察
    add_section_slide(prs, "一", "市场洞察：企业会议效率困境", COLORS['light'])

    add_content_slide(prs, "企业每年在低效会议上浪费超过3100亿美元",
                     table_data=[
                         ["痛点", "影响比例"],
                         ["会议记录不完整", "78%"],
                         ["会后无法追溯决议", "65%"],
                         ["跨语言沟通障碍", "52%"],
                         ["会议时间过长", "71%"],
                         ["行动项跟进缺失", "68%"]
                     ])

    add_chart_slide(prs, "知识工作者每周花费23小时在会议上",
                   os.path.join(assets_dir, "meeting_time_chart.png"),
                   "数据来源：哈佛商业评论 2023年企业生产力报告")

    add_content_slide(prs, "传统会议工具已无法满足现代企业需求",
                     table_data=[
                         ["维度", "传统电话", "视频会议", "AI会议手机"],
                         ["实时转写", "❌", "基础", "✅ 99.2%"],
                         ["多语翻译", "❌", "付费", "✅ 32语言"],
                         ["智能摘要", "❌", "❌", "✅ 自动"],
                         ["知识沉淀", "❌", "录像", "✅ 结构化"],
                     ])

    # 第二章：产品定位
    add_section_slide(prs, "二", "产品定位：AI智能会议手机的核心价值", COLORS['light'])

    add_content_slide(prs, "AI智能会议手机：让会议从成本中心变为价值中心",
                     bullets=[
                         "一部手机 = 会议记录员 + 同声翻译 + 知识管理员",
                         "效率倍增 - 会后0分钟产出结构化纪要",
                         "无障碍沟通 - 32种语言实时互译",
                         "知识资产化 - 会议内容自动沉淀为企业知识库"
                     ])

    add_chart_slide(prs, "产品差异化定位：会议场景的垂直深耕",
                   os.path.join(assets_dir, "positioning_matrix.png"))

    # 第三章：功能详解
    add_section_slide(prs, "三", "功能详解：六大AI核心能力", COLORS['light'])

    add_content_slide(prs, "核心能力一：360°全向拾音 + 智能降噪",
                     bullets=[
                         "8麦克风阵列：360°无死角拾音",
                         "拾音半径：10米有效范围",
                         "智能降噪：AI深度学习降噪算法",
                         "信噪比 > 75dB，降噪深度 -35dB",
                         "说话人分离：最多12人"
                     ])

    add_chart_slide(prs, "核心能力二：实时语音转写 (99.2%准确率)",
                   os.path.join(assets_dir, "transcription_accuracy.png"))

    add_content_slide(prs, "核心能力三：32语言实时翻译",
                     bullets=[
                         "主流语言（8种）：延迟 < 1秒",
                         "中文、英语、日语、韩语、法语、德语、西班牙语、俄语",
                         "扩展语言（24种）：延迟 < 2秒",
                         "实时字幕 / 语音播报 / 文档输出三种模式"
                     ])

    add_chart_slide(prs, "核心能力四：AI智能摘要与行动项提取",
                   os.path.join(assets_dir, "ai_summary_flow.png"))

    add_content_slide(prs, "核心能力五：企业知识库智能沉淀",
                     bullets=[
                         "自动归档：按项目/部门/时间自动分类",
                         "智能标签生成，关联会议识别",
                         "自然语言搜索：如\"上季度产品会议中关于定价的讨论\"",
                         "企业级权限控制，数据加密存储"
                     ])

    add_chart_slide(prs, "核心能力六：多端同步与生态集成",
                   os.path.join(assets_dir, "ecosystem_integration.png"))

    # 第四章：技术架构
    add_section_slide(prs, "四", "技术架构：端云协同的智能引擎", COLORS['light'])

    add_chart_slide(prs, "端云协同架构确保性能与隐私双保障",
                   os.path.join(assets_dir, "tech_architecture.png"))

    add_content_slide(prs, "数据安全与隐私保护是我们的底线",
                     bullets=[
                         "✅ ISO 27001 已通过",
                         "✅ SOC 2 Type II 已通过",
                         "✅ GDPR 合规",
                         "✅ 等保三级 已通过",
                         "端到端加密：AES-256 + TLS 1.3",
                         "支持私有云本地化部署"
                     ])

    # 第五章：商业价值
    add_section_slide(prs, "五", "商业价值：投资回报与效率提升", COLORS['light'])

    add_chart_slide(prs, "企业使用AI智能会议手机可节省47%的会议相关时间",
                   os.path.join(assets_dir, "roi_comparison.png"))

    add_chart_slide(prs, "投资回报分析：6个月收回成本",
                   os.path.join(assets_dir, "payback_analysis.png"),
                   "100人企业示例：年化ROI 245%，投资回收期5.8个月")

    # 第六章：客户案例
    add_section_slide(prs, "六", "客户案例：标杆企业实践", COLORS['light'])

    add_content_slide(prs, "案例一：某跨国制造企业",
                     bullets=[
                         "行业：汽车零部件制造 | 规模：12,000名员工",
                         "痛点：中德日三国团队沟通效率低",
                         "效果：跨国会议效率 +210%",
                         "效果：月度翻译成本 -85%",
                         "效果：项目交付周期 -18%",
                         "\"AI智能会议手机彻底改变了我们跨国协作的方式。\" — CIO"
                     ])

    add_content_slide(prs, "案例二：某金融科技公司",
                     bullets=[
                         "行业：金融科技 | 规模：800名员工",
                         "痛点：会议决策追溯困难，合规审计挑战",
                         "效果：合规审计效率 +300%",
                         "效果：决策可追溯性 100%覆盖",
                         "效果：知识复用率 +156%",
                         "\"结构化的会议记录让我们的合规工作变得前所未有的轻松。\" — 合规总监"
                     ])

    add_content_slide(prs, "案例三：某互联网科技公司",
                     bullets=[
                         "行业：互联网/SaaS | 规模：2,500名员工",
                         "痛点：远程团队信息同步困难",
                         "效果：远程会议参与度 +67%",
                         "效果：信息遗漏投诉 -92%",
                         "效果：产品迭代速度 +23%",
                         "\"现在每个团队成员都能快速获取任何历史会议的关键信息。\" — 产品VP"
                     ])

    # 第七章：产品路线
    add_section_slide(prs, "七", "产品路线：未来演进计划", COLORS['light'])

    add_chart_slide(prs, "2024-2025产品演进路线图",
                   os.path.join(assets_dir, "roadmap_timeline.png"))

    add_content_slide(prs, "未来愿景：AI会议助手成为您的虚拟参会者",
                     bullets=[
                         "智能议程管理 - 自动安排会议时间，会前资料智能推送",
                         "实时决策支持 - 历史数据实时调取，竞品信息智能提示",
                         "会后自动执行 - 待办自动分配，进度智能追踪，风险主动预警"
                     ])

    # 第八章：行动号召
    add_section_slide(prs, "八", "行动号召", COLORS['dark_bg'])

    add_cta_slide(prs, "现在就开启您的智能会议之旅",
                 steps=[
                     ("1️⃣", "预约产品演示", "本周"),
                     ("2️⃣", "10台试用部署", "2周"),
                     ("3️⃣", "企业级采购", "30天"),
                 ],
                 contact_info=[
                     "📞 400-888-XXXX",
                     "🌐 www.ai-meeting.com",
                     "📧 sales@ai-meeting.com"
                 ])

    # 感谢页
    add_title_slide(prs, "感谢聆听", "让每一次会议都创造价值\n\nAI智能会议手机 - 企业智能会议解决方案")

    # 附录
    add_content_slide(prs, "附录：技术规格表",
                     table_data=[
                         ["参数", "规格"],
                         ["处理器", "旗舰8核 + 独立NPU"],
                         ["内存", "12GB LPDDR5"],
                         ["存储", "256GB/512GB"],
                         ["电池", "5000mAh + 65W快充"],
                         ["屏幕", "6.7\" AMOLED 120Hz"],
                         ["最长录音", "8小时连续"],
                         ["离线转写", "支持"],
                         ["云端存储", "无限（企业版）"],
                     ])

    # 保存文件
    output_path = os.path.join(output_dir, "presentation.pptx")
    prs.save(output_path)
    print(f"PPTX文件已生成：{output_path}")

    return output_path

if __name__ == "__main__":
    create_presentation()
