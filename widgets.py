import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta
from models import Table, Package, Order, generate_order_id, PACKAGES
from utils import format_duration, calculate_amount, get_status_color, get_status_text, get_status_icon

class StatCard(ctk.CTkFrame):
    def __init__(self, master, title, value, icon, color, **kwargs):
        super().__init__(master, corner_radius=15, **kwargs)
        
        self.configure(fg_color=color)
        
        icon_label = ctk.CTkLabel(self, text=icon, font=ctk.CTkFont(size=28))
        icon_label.pack(side="left", padx=15, pady=10)
        
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.pack(side="left", padx=10, pady=10, fill="both", expand=True)
        
        self.title_label = ctk.CTkLabel(info_frame, text=title, font=ctk.CTkFont(size=14), text_color="white")
        self.title_label.pack(anchor="w")
        
        self.value_label = ctk.CTkLabel(info_frame, text=value, font=ctk.CTkFont(size=22, weight="bold"), text_color="white")
        self.value_label.pack(anchor="w", pady=(5, 0))
        
    def set_value(self, value):
        self.value_label.configure(text=value)
        
    def set_title(self, title):
        self.title_label.configure(text=title)

class TableCard(ctk.CTkFrame):
    def __init__(self, master, table: Table, app, **kwargs):
        super().__init__(master, corner_radius=15, **kwargs)
        
        self.table = table
        self.app = app
        
        fg_color, bg_color = get_status_color(table.status)
        self.configure(fg_color="white", border_width=2, border_color=fg_color)
        
        # 顶部状态条
        status_frame = ctk.CTkFrame(self, fg_color=fg_color, corner_radius=15)
        status_frame.pack(fill="x", padx=0, pady=0)
        
        status_inner = ctk.CTkFrame(status_frame, fg_color="transparent")
        status_inner.pack(fill="x", padx=15, pady=10)
        
        table_number_label = ctk.CTkLabel(status_inner, text=f"桌{table.table_number}", 
                                           font=ctk.CTkFont(size=18, weight="bold"), text_color="white")
        table_number_label.pack(side="left")
        
        status_label = ctk.CTkLabel(status_inner, text=f"{get_status_icon(table.status)} {get_status_text(table.status)}", 
                                    font=ctk.CTkFont(size=14, weight="bold"), text_color="white")
        status_label.pack(side="right")
        
        # 内容区域
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        if table.status == "available":
            # 空闲状态
            empty_label = ctk.CTkLabel(content_frame, text="桌子空闲，可开台", 
                                        font=ctk.CTkFont(size=14), text_color="gray")
            empty_label.pack(pady=20)
            
            open_btn = ctk.CTkButton(content_frame, text="开台", command=lambda: self.app.open_table(table.table_number),
                                     corner_radius=8, height=35, font=ctk.CTkFont(size=14))
            open_btn.pack(fill="x", pady=(10, 0))
            
        elif table.status == "cleaning":
            # 清洁中
            clean_label = ctk.CTkLabel(content_frame, text="桌子清洁中...", 
                                        font=ctk.CTkFont(size=14), text_color="gray")
            clean_label.pack(pady=20)
            
            clean_btn = ctk.CTkButton(content_frame, text="清洁完成", command=lambda: self.app.mark_cleaned(table.table_number),
                                      corner_radius=8, height=35, font=ctk.CTkFont(size=14), fg_color="#27ae60")
            clean_btn.pack(fill="x", pady=(10, 0))
            
        else:
            # 占用或待结账
            info_grid = ctk.CTkFrame(content_frame, fg_color="transparent")
            info_grid.pack(fill="x")
            
            # 人数
            people_frame = ctk.CTkFrame(info_grid, fg_color="transparent")
            people_frame.pack(side="left", expand=True, fill="x")
            people_title_frame = ctk.CTkFrame(people_frame, fg_color="transparent")
            people_title_frame.pack()
            ctk.CTkLabel(people_title_frame, text="👥", font=ctk.CTkFont(size=14)).pack(side="left")
            ctk.CTkLabel(people_title_frame, text="人数", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left", padx=(2, 0))
            ctk.CTkLabel(people_frame, text=str(table.people_count), font=ctk.CTkFont(size=16, weight="bold")).pack()
            
            # 套餐
            package_frame = ctk.CTkFrame(info_grid, fg_color="transparent")
            package_frame.pack(side="left", expand=True, fill="x")
            package_title_frame = ctk.CTkFrame(package_frame, fg_color="transparent")
            package_title_frame.pack()
            ctk.CTkLabel(package_title_frame, text="📦", font=ctk.CTkFont(size=14)).pack(side="left")
            ctk.CTkLabel(package_title_frame, text="套餐", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left", padx=(2, 0))
            package_name = table.current_package.name if table.current_package else "-"
            ctk.CTkLabel(package_frame, text=package_name, font=ctk.CTkFont(size=16, weight="bold")).pack()
            
            # 时长
            duration_frame = ctk.CTkFrame(info_grid, fg_color="transparent")
            duration_frame.pack(side="left", expand=True, fill="x")
            duration_title_frame = ctk.CTkFrame(duration_frame, fg_color="transparent")
            duration_title_frame.pack()
            ctk.CTkLabel(duration_title_frame, text="⏱️", font=ctk.CTkFont(size=14)).pack(side="left")
            ctk.CTkLabel(duration_title_frame, text="时长", font=ctk.CTkFont(size=12), text_color="gray").pack(side="left", padx=(2, 0))
            duration_text = format_duration(table.duration)
            ctk.CTkLabel(duration_frame, text=duration_text, font=ctk.CTkFont(size=16, weight="bold")).pack()
            
            # 金额
            amount_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
            amount_frame.pack(fill="x", pady=(15, 10))
            
            amount_title_frame = ctk.CTkFrame(amount_frame, fg_color="transparent")
            amount_title_frame.pack()
            ctk.CTkLabel(amount_title_frame, text="💵", font=ctk.CTkFont(size=16)).pack(side="left")
            ctk.CTkLabel(amount_title_frame, text="当前金额", font=ctk.CTkFont(size=14), text_color="gray").pack(side="left", padx=(3, 0))
            
            ctk.CTkLabel(amount_frame, text=f"¥{table.current_amount:.2f}", 
                        font=ctk.CTkFont(size=24, weight="bold"), text_color="#e74c3c").pack(pady=(5, 0))
            
            # 按钮区域
            btn_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
            btn_frame.pack(fill="x", pady=(10, 0))
            
            if table.status == "occupied":
                add_time_btn = ctk.CTkButton(btn_frame, text="续时", command=lambda: self.app.add_time(table.table_number),
                                              corner_radius=8, height=35, font=ctk.CTkFont(size=14))
                add_time_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
                
                checkout_btn = ctk.CTkButton(btn_frame, text="结账", command=lambda: self.app.checkout(table.table_number),
                                             corner_radius=8, height=35, font=ctk.CTkFont(size=14), fg_color="#e67e22")
                checkout_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))
            else:  # pending
                checkout_btn = ctk.CTkButton(btn_frame, text="结账", command=lambda: self.app.checkout(table.table_number),
                                             corner_radius=8, height=35, font=ctk.CTkFont(size=14), fg_color="#e67e22")
                checkout_btn.pack(fill="x")

class ModalDialog(ctk.CTkToplevel):
    def __init__(self, parent, title: str, mode: str, table: Table = None, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.title(title)
        self.geometry("400x350")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self.parent = parent
        self.mode = mode
        self.table = table
        
        self._setup_ui()
        
        # 居中显示
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_reqwidth()) // 2
        y = (self.winfo_screenheight() - self.winfo_reqheight()) // 2
        self.geometry(f"+{x}+{y}")
        
    def _setup_ui(self):
        # 主容器
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        if self.mode == "open_table":
            self._setup_open_table_ui(main_frame)
        elif self.mode == "add_time":
            self._setup_add_time_ui(main_frame)
        elif self.mode == "checkout":
            self._setup_checkout_ui(main_frame)
            
    def _setup_open_table_ui(self, frame):
        # 桌号显示
        table_frame = ctk.CTkFrame(frame, fg_color="transparent")
        table_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(table_frame, text="桌号:", font=ctk.CTkFont(size=14)).pack(side="left")
        ctk.CTkLabel(table_frame, text=f"桌{self.table.table_number}", 
                    font=ctk.CTkFont(size=16, weight="bold"), text_color="#3498db").pack(side="left", padx=10)
        
        # 选择套餐
        package_frame = ctk.CTkFrame(frame, fg_color="transparent")
        package_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(package_frame, text="选择套餐:", font=ctk.CTkFont(size=14)).pack(anchor="w")
        
        self.package_var = ctk.StringVar(value=PACKAGES[0].name)
        package_menu = ctk.CTkOptionMenu(package_frame, variable=self.package_var,
                                         values=[p.name for p in PACKAGES],
                                         width=300, height=35, corner_radius=8)
        package_menu.pack(fill="x", pady=(5, 0))
        
        # 输入人数
        people_frame = ctk.CTkFrame(frame, fg_color="transparent")
        people_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(people_frame, text="人数:", font=ctk.CTkFont(size=14)).pack(anchor="w")
        
        self.people_var = ctk.StringVar(value="4")
        people_entry = ctk.CTkEntry(people_frame, textvariable=self.people_var,
                                    width=300, height=35, corner_radius=8,
                                    font=ctk.CTkFont(size=14))
        people_entry.pack(fill="x", pady=(5, 0))
        
        # 按钮区域
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="取消", command=self.destroy,
                                   corner_radius=8, height=35, font=ctk.CTkFont(size=14),
                                   fg_color=("gray75", "gray30"))
        cancel_btn.pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        confirm_btn = ctk.CTkButton(btn_frame, text="确认开台", command=self._confirm_open_table,
                                    corner_radius=8, height=35, font=ctk.CTkFont(size=14, weight="bold"))
        confirm_btn.pack(side="left", expand=True, fill="x", padx=(10, 0))
        
    def _setup_add_time_ui(self, frame):
        # 当前信息显示
        info_frame = ctk.CTkFrame(frame, fg_color="transparent")
        info_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(info_frame, text=f"桌号: 桌{self.table.table_number}", font=ctk.CTkFont(size=14)).pack(anchor="w")
        ctk.CTkLabel(info_frame, text=f"套餐: {self.table.current_package.name}", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(5, 0))
        ctk.CTkLabel(info_frame, text=f"当前时长: {format_duration(self.table.duration)}", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=(5, 0))
        
        # 续时选择
        time_frame = ctk.CTkFrame(frame, fg_color="transparent")
        time_frame.pack(fill="x", pady=20)
        
        ctk.CTkLabel(time_frame, text="续时时长:", font=ctk.CTkFont(size=14)).pack(anchor="w")
        
        self.time_var = ctk.StringVar(value="1小时")
        time_options = ["30分钟", "1小时", "2小时", "3小时", "4小时"]
        time_menu = ctk.CTkOptionMenu(time_frame, variable=self.time_var,
                                      values=time_options,
                                      width=300, height=35, corner_radius=8)
        time_menu.pack(fill="x", pady=(5, 0))
        
        # 按钮区域
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=20)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="取消", command=self.destroy,
                                   corner_radius=8, height=35, font=ctk.CTkFont(size=14),
                                   fg_color=("gray75", "gray30"))
        cancel_btn.pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        confirm_btn = ctk.CTkButton(btn_frame, text="确认续时", command=self._confirm_add_time,
                                    corner_radius=8, height=35, font=ctk.CTkFont(size=14, weight="bold"))
        confirm_btn.pack(side="left", expand=True, fill="x", padx=(10, 0))
        
    def _setup_checkout_ui(self, frame):
        # 账单信息
        bill_frame = ctk.CTkFrame(frame, fg_color="transparent")
        bill_frame.pack(fill="x", pady=10)
        
        # 计算最终金额（更新当前时间的金额）
        now = datetime.now()
        current_duration = now - self.table.start_time
        final_amount = calculate_amount(self.table.start_time, self.table.current_package)
        
        info_list = [
            ("桌号", f"桌{self.table.table_number}"),
            ("套餐", self.table.current_package.name if self.table.current_package else "-"),
            ("人数", str(self.table.people_count)),
            ("开始时间", self.table.start_time.strftime("%Y-%m-%d %H:%M") if self.table.start_time else "-"),
            ("结束时间", now.strftime("%Y-%m-%d %H:%M")),
            ("总时长", format_duration(current_duration)),
            ("单价", f"¥{self.table.current_package.price_per_hour:.2f}/小时" if self.table.current_package else "-"),
        ]
        
        for label, value in info_list:
            row_frame = ctk.CTkFrame(bill_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=2)
            
            ctk.CTkLabel(row_frame, text=f"{label}:", font=ctk.CTkFont(size=13), width=100, anchor="w").pack(side="left")
            ctk.CTkLabel(row_frame, text=value, font=ctk.CTkFont(size=13)).pack(side="left")
        
        # 金额显示
        amount_frame = ctk.CTkFrame(frame, fg_color="#e8f5e9", corner_radius=10)
        amount_frame.pack(fill="x", pady=15)
        
        ctk.CTkLabel(amount_frame, text="应付金额", font=ctk.CTkFont(size=14)).pack(pady=(10, 0))
        ctk.CTkLabel(amount_frame, text=f"¥{final_amount:.2f}", 
                    font=ctk.CTkFont(size=28, weight="bold"), text_color="#27ae60").pack(pady=(5, 10))
        
        self.final_amount = final_amount
        self.final_duration = current_duration
        
        # 按钮区域
        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=10)
        
        cancel_btn = ctk.CTkButton(btn_frame, text="取消", command=self.destroy,
                                   corner_radius=8, height=35, font=ctk.CTkFont(size=14),
                                   fg_color=("gray75", "gray30"))
        cancel_btn.pack(side="left", expand=True, fill="x", padx=(0, 10))
        
        confirm_btn = ctk.CTkButton(btn_frame, text="确认结账", command=self._confirm_checkout,
                                    corner_radius=8, height=35, font=ctk.CTkFont(size=14, weight="bold"),
                                    fg_color="#e67e22")
        confirm_btn.pack(side="left", expand=True, fill="x", padx=(10, 0))
        
    def _confirm_open_table(self):
        # 获取选择的套餐
        package_name = self.package_var.get()
        package = next((p for p in PACKAGES if p.name == package_name), PACKAGES[0])
        
        # 获取人数
        try:
            people_count = int(self.people_var.get())
            if people_count <= 0:
                messagebox.showerror("错误", "人数必须大于0")
                return
        except ValueError:
            messagebox.showerror("错误", "请输入有效的人数")
            return
        
        # 更新桌子状态
        self.table.status = "occupied"
        self.table.people_count = people_count
        self.table.current_package = package
        self.table.start_time = datetime.now()
        self.table.duration = timedelta(seconds=0)
        self.table.current_amount = 0.0
        
        # 保存数据并刷新UI
        self.parent._save_data()
        self.parent.refresh_ui()
        
        messagebox.showinfo("开台成功", f"桌{self.table.table_number}已成功开台\n套餐: {package.name}\n人数: {people_count}")
        self.destroy()
        
    def _confirm_add_time(self):
        time_text = self.time_var.get()
        
        # 解析续时时长
        if "分钟" in time_text:
            minutes = int(time_text.replace("分钟", ""))
            add_duration = timedelta(minutes=minutes)
        else:
            hours = int(time_text.replace("小时", ""))
            add_duration = timedelta(hours=hours)
        
        # 更新时长和金额
        self.table.duration += add_duration
        
        # 重新计算金额
        total_duration = self.table.duration
        if self.table.current_package:
            total_hours = total_duration.total_seconds() / 3600
            import math
            rounded_hours = math.ceil(total_hours)
            self.table.current_amount = rounded_hours * self.table.current_package.price_per_hour
        
        # 保存数据并刷新UI
        self.parent._save_data()
        self.parent.refresh_ui()
        
        messagebox.showinfo("续时成功", f"桌{self.table.table_number}已成功续时\n续时时长: {time_text}\n当前金额: ¥{self.table.current_amount:.2f}")
        self.destroy()
        
    def _confirm_checkout(self):
        # 创建订单记录
        order = Order(
            order_id=generate_order_id(),
            table_number=self.table.table_number,
            package=self.table.current_package,
            people_count=self.table.people_count,
            start_time=self.table.start_time,
            end_time=datetime.now(),
            duration=self.final_duration,
            total_amount=self.final_amount,
            status="completed"
        )
        
        # 添加到已完成订单
        self.parent.completed_orders.append(order)
        
        # 更新桌子状态为清洁中
        self.table.status = "cleaning"
        self.table.people_count = 0
        self.table.current_package = None
        self.table.start_time = None
        self.table.duration = timedelta(seconds=0)
        self.table.current_amount = 0.0
        
        # 保存数据并刷新UI
        self.parent._save_data()
        self.parent.refresh_ui()
        
        messagebox.showinfo("结账成功", 
                          f"订单号: {order.order_id}\n"
                          f"桌号: 桌{self.table.table_number}\n"
                          f"时长: {format_duration(self.final_duration)}\n"
                          f"金额: ¥{self.final_amount:.2f}\n\n"
                          f"桌子已标记为清洁中")
        self.destroy()
