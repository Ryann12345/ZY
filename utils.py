from datetime import datetime, timedelta
from typing import Optional
from models import Package

def format_duration(duration: timedelta) -> str:
    """格式化时长"""
    total_seconds = int(duration.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    
    if hours > 0 and minutes > 0:
        return f"{hours}小时{minutes}分钟"
    elif hours > 0:
        return f"{hours}小时"
    elif minutes > 0:
        return f"{minutes}分钟"
    else:
        return "0分钟"

def format_time(dt: Optional[datetime]) -> str:
    """格式化时间"""
    if dt is None:
        return "-"
    return dt.strftime("%Y-%m-%d %H:%M")

def calculate_amount(start_time: Optional[datetime], 
                    package: Optional[Package],
                    additional_duration: Optional[timedelta] = None) -> float:
    """
    计算金额
    参数:
        start_time: 开始时间
        package: 套餐
        additional_duration: 额外时长（用于续时）
    返回:
        金额
    """
    if start_time is None or package is None:
        return 0.0
    
    # 计算已用时长
    if additional_duration:
        duration = additional_duration
    else:
        now = datetime.now()
        duration = now - start_time
    
    # 计算小时数，不足1小时按1小时计算
    total_seconds = duration.total_seconds()
    hours = total_seconds / 3600
    
    # 向上取整，不足1小时按1小时计算
    import math
    rounded_hours = math.ceil(hours)
    
    return rounded_hours * package.price_per_hour

def get_status_color(status: str) -> tuple:
    """
    获取状态颜色
    返回: (前景色, 背景色)
    """
    status_colors = {
        "available": ("#27ae60", "#e8f5e9"),  # 绿色，空闲
        "occupied": ("#3498db", "#e3f2fd"),   # 蓝色，使用中
        "pending": ("#e67e22", "#fff3e0"),    # 橙色，待结账
        "cleaning": ("#e74c3c", "#ffebee"),   # 红色，清洁中
    }
    return status_colors.get(status, ("#95a5a6", "#f5f5f5"))

def get_status_text(status: str) -> str:
    """获取状态文本"""
    status_texts = {
        "available": "空闲",
        "occupied": "使用中",
        "pending": "待结账",
        "cleaning": "清洁中",
    }
    return status_texts.get(status, "未知")

def get_status_icon(status: str) -> str:
    """获取状态图标"""
    status_icons = {
        "available": "🟢",
        "occupied": "🔵",
        "pending": "🟠",
        "cleaning": "🔴",
    }
    return status_icons.get(status, "⚪")

def validate_people_count(count: int, package: Optional[Package]) -> tuple:
    """
    验证人数是否符合套餐要求
    返回: (是否有效, 错误信息)
    """
    if count <= 0:
        return False, "人数必须大于0"
    
    if package is None:
        return True, ""
    
    # 根据套餐描述判断人数范围
    description = package.description.lower()
    
    if "散台" in package.name or "散台" in description:
        if count < 2 or count > 4:
            return False, f"散台适合2-4人，当前人数: {count}"
    elif "普通" in package.name or "普通" in description:
        if count < 4 or count > 6:
            return False, f"普通包间适合4-6人，当前人数: {count}"
    elif "豪华" in package.name or "豪华" in description:
        if count < 6 or count > 8:
            return False, f"豪华包间适合6-8人，当前人数: {count}"
    elif "vip" in package.name.lower() or "VIP" in package.name:
        if count < 8 or count > 12:
            return False, f"VIP包间适合8-12人，当前人数: {count}"
    
    return True, ""
