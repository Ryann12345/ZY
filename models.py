from datetime import datetime, timedelta
from typing import Optional, List
from dataclasses import dataclass, field
import uuid

@dataclass
class Package:
    name: str
    price_per_hour: float
    description: str = ""
    
    def to_dict(self):
        return {
            "name": self.name,
            "price_per_hour": self.price_per_hour,
            "description": self.description
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            price_per_hour=data["price_per_hour"],
            description=data.get("description", "")
        )

@dataclass
class Table:
    table_number: int
    status: str = "available"  # available, occupied, pending, cleaning
    people_count: int = 0
    current_package: Optional[Package] = None
    start_time: Optional[datetime] = None
    duration: timedelta = field(default_factory=lambda: timedelta(seconds=0))
    current_amount: float = 0.0
    
    def to_dict(self):
        return {
            "table_number": self.table_number,
            "status": self.status,
            "people_count": self.people_count,
            "current_package": self.current_package.to_dict() if self.current_package else None,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "duration": self.duration.total_seconds(),
            "current_amount": self.current_amount
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            table_number=data["table_number"],
            status=data["status"],
            people_count=data["people_count"],
            current_package=Package.from_dict(data["current_package"]) if data["current_package"] else None,
            start_time=datetime.fromisoformat(data["start_time"]) if data["start_time"] else None,
            duration=timedelta(seconds=data["duration"]),
            current_amount=data["current_amount"]
        )

@dataclass
class Order:
    order_id: str
    table_number: int
    package: Optional[Package] = None
    people_count: int = 0
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration: timedelta = field(default_factory=lambda: timedelta(seconds=0))
    total_amount: float = 0.0
    status: str = "completed"  # active, completed, cancelled
    
    def to_dict(self):
        return {
            "order_id": self.order_id,
            "table_number": self.table_number,
            "package": self.package.to_dict() if self.package else None,
            "people_count": self.people_count,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration": self.duration.total_seconds(),
            "total_amount": self.total_amount,
            "status": self.status
        }
    
    @classmethod
    def from_dict(cls, data):
        return cls(
            order_id=data["order_id"],
            table_number=data["table_number"],
            package=Package.from_dict(data["package"]) if data["package"] else None,
            people_count=data["people_count"],
            start_time=datetime.fromisoformat(data["start_time"]) if data["start_time"] else None,
            end_time=datetime.fromisoformat(data["end_time"]) if data["end_time"] else None,
            duration=timedelta(seconds=data["duration"]),
            total_amount=data["total_amount"],
            status=data["status"]
        )

PACKAGES = [
    Package(name="普通包间", price_per_hour=30, description="4-6人普通包间"),
    Package(name="豪华包间", price_per_hour=50, description="6-8人豪华包间，配零食饮料"),
    Package(name="VIP包间", price_per_hour=80, description="8-12人VIP包间，配豪华服务"),
    Package(name="散台", price_per_hour=20, description="2-4人散台区域")
]

def generate_order_id():
    return f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:4].upper()}"

def generate_test_data() -> List[Table]:
    tables = []
    
    # 1号桌：空闲
    tables.append(Table(table_number=1, status="available"))
    
    # 2号桌：正在使用，已开台1.5小时，普通包间，4人
    start_time_2 = datetime.now() - timedelta(hours=1, minutes=30)
    tables.append(Table(
        table_number=2,
        status="occupied",
        people_count=4,
        current_package=PACKAGES[0],
        start_time=start_time_2,
        duration=timedelta(hours=1, minutes=30),
        current_amount=45.0
    ))
    
    # 3号桌：待结账，已开台3小时，豪华包间，6人
    start_time_3 = datetime.now() - timedelta(hours=3)
    tables.append(Table(
        table_number=3,
        status="pending",
        people_count=6,
        current_package=PACKAGES[1],
        start_time=start_time_3,
        duration=timedelta(hours=3),
        current_amount=150.0
    ))
    
    # 4号桌：正在使用，已开台2小时，VIP包间，8人
    start_time_4 = datetime.now() - timedelta(hours=2)
    tables.append(Table(
        table_number=4,
        status="occupied",
        people_count=8,
        current_package=PACKAGES[2],
        start_time=start_time_4,
        duration=timedelta(hours=2),
        current_amount=160.0
    ))
    
    # 5号桌：空闲
    tables.append(Table(table_number=5, status="available"))
    
    # 6号桌：清洁中
    tables.append(Table(table_number=6, status="cleaning"))
    
    # 7号桌：正在使用，已开台45分钟，散台，3人
    start_time_7 = datetime.now() - timedelta(minutes=45)
    tables.append(Table(
        table_number=7,
        status="occupied",
        people_count=3,
        current_package=PACKAGES[3],
        start_time=start_time_7,
        duration=timedelta(minutes=45),
        current_amount=15.0
    ))
    
    # 8号桌：待结账，已开台2.5小时，普通包间，5人
    start_time_8 = datetime.now() - timedelta(hours=2, minutes=30)
    tables.append(Table(
        table_number=8,
        status="pending",
        people_count=5,
        current_package=PACKAGES[0],
        start_time=start_time_8,
        duration=timedelta(hours=2, minutes=30),
        current_amount=75.0
    ))
    
    # 9号桌：空闲
    tables.append(Table(table_number=9, status="available"))
    
    return tables

def generate_completed_orders() -> List[Order]:
    orders = []
    
    # 昨天的订单
    yesterday = datetime.now() - timedelta(days=1)
    
    order1 = Order(
        order_id=generate_order_id(),
        table_number=2,
        package=PACKAGES[0],
        people_count=4,
        start_time=yesterday.replace(hour=14, minute=0, second=0),
        end_time=yesterday.replace(hour=17, minute=30, second=0),
        duration=timedelta(hours=3, minutes=30),
        total_amount=105.0,
        status="completed"
    )
    orders.append(order1)
    
    order2 = Order(
        order_id=generate_order_id(),
        table_number=3,
        package=PACKAGES[1],
        people_count=6,
        start_time=yesterday.replace(hour=18, minute=0, second=0),
        end_time=yesterday.replace(hour=22, minute=0, second=0),
        duration=timedelta(hours=4),
        total_amount=200.0,
        status="completed"
    )
    orders.append(order2)
    
    # 今天的订单
    today = datetime.now()
    
    order3 = Order(
        order_id=generate_order_id(),
        table_number=5,
        package=PACKAGES[3],
        people_count=2,
        start_time=today.replace(hour=10, minute=0, second=0),
        end_time=today.replace(hour=12, minute=30, second=0),
        duration=timedelta(hours=2, minutes=30),
        total_amount=50.0,
        status="completed"
    )
    orders.append(order3)
    
    order4 = Order(
        order_id=generate_order_id(),
        table_number=6,
        package=PACKAGES[2],
        people_count=10,
        start_time=today.replace(hour=9, minute=0, second=0),
        end_time=today.replace(hour=13, minute=0, second=0),
        duration=timedelta(hours=4),
        total_amount=320.0,
        status="completed"
    )
    orders.append(order4)
    
    return orders
