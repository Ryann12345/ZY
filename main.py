import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, timedelta
import json
import os
from models import Table, Order, Package, generate_test_data
from utils import format_duration, calculate_amount, format_time
from widgets import TableCard, StatCard, ModalDialog

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class BoardGameStoreApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("桌游店开台计费系统")
        self.geometry("1400x900")
        self.resizable(True, True)
        
        self.tables = generate_test_data()
        self.orders = []
        self.completed_orders = []
        
        self._setup_ui()
        self._load_data()
        self.refresh_ui()
        
    def _setup_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)
        
        logo_label = ctk.CTkLabel(self.sidebar, text="🎲 桌游计费", font=ctk.CTkFont(size=20, weight="bold"))
        logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.nav_dashboard = ctk.CTkButton(self.sidebar, text="📊 收银看板", command=self.show_dashboard,
                                              corner_radius=8, height=40, font=ctk.CTkFont(size=14))
        self.nav_dashboard.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.nav_history = ctk.CTkButton(self.sidebar, text="📜 历史订单", command=self.show_history,
                                          corner_radius=8, height=40, font=ctk.CTkFont(size=14))
        self.nav_history.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        self.nav_settings = ctk.CTkButton(self.sidebar, text="⚙️ 系统设置", command=self.show_settings,
                                           corner_radius=8, height=40, font=ctk.CTkFont(size=14))
        self.nav_settings.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        
        version_label = ctk.CTkLabel(self.sidebar, text="版本 1.0.0", font=ctk.CTkFont(size=10))
        version_label.grid(row=6, column=0, padx=20, pady=20)
        
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="#f5f7fa")
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        
        self.dashboard_frame = ctk.CTkFrame(self.main_frame, corner_radius=0, fg_color="transparent")
        self.history_frame = ctk.CTkFrame(self.main_frame, corner_radius=0, fg_color="transparent")
        self.settings_frame = ctk.CTkFrame(self.main_frame, corner_radius=0, fg_color="transparent")
        
        self._setup_dashboard()
        self._setup_history()
        self._setup_settings()
        
        self.show_dashboard()
        
    def _setup_dashboard(self):
        self.dashboard_frame.grid_rowconfigure(1, weight=1)
        self.dashboard_frame.grid_columnconfigure(0, weight=1)
        
        stats_frame = ctk.CTkFrame(self.dashboard_frame, corner_radius=15, fg_color="white")
        stats_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        self.stat_income = StatCard(stats_frame, title="今日收入", value="¥0.00", icon="💰", color="#3498db")
        self.stat_income.pack(side="left", padx=20, pady=15, expand=True, fill="x")
        
        self.stat_in_use = StatCard(stats_frame, title="在用桌数", value="0/0", icon="🟢", color="#2ecc71")
        self.stat_in_use.pack(side="left", padx=20, pady=15, expand=True, fill="x")
        
        self.stat_pending = StatCard(stats_frame, title="待结账数", value="0", icon="🔶", color="#e67e22")
        self.stat_pending.pack(side="left", padx=20, pady=15, expand=True, fill="x")
        
        tables_frame_container = ctk.CTkFrame(self.dashboard_frame, corner_radius=15, fg_color="transparent")
        tables_frame_container.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        canvas = ctk.CTkCanvas(tables_frame_container, bg="#f5f7fa", highlightthickness=0)
        scrollbar = ctk.CTkScrollbar(tables_frame_container, orientation="vertical", command=canvas.yview)
        self.tables_frame = ctk.CTkFrame(canvas, fg_color="transparent")
        
        self.tables_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=self.tables_frame, anchor="nw", width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        def _on_canvas_configure(event):
            canvas.itemconfig("all", width=event.width)
        
        canvas.bind("<Configure>", _on_canvas_configure)
        
    def _setup_history(self):
        self.history_frame.grid_rowconfigure(1, weight=1)
        self.history_frame.grid_columnconfigure(0, weight=1)
        
        header_frame = ctk.CTkFrame(self.history_frame, corner_radius=15, fg_color="white")
        header_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        title_label = ctk.CTkLabel(header_frame, text="📜 历史订单查询", font=ctk.CTkFont(size=18, weight="bold"))
        title_label.pack(side="left", padx=20, pady=15)
        
        search_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        search_frame.pack(side="right", padx=20, pady=15)
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="搜索桌号或订单号...", width=200, corner_radius=8)
        self.search_entry.pack(side="left", padx=(0, 10))
        
        search_btn = ctk.CTkButton(search_frame, text="搜索", command=self.search_orders, corner_radius=8, width=80)
        search_btn.pack(side="left")
        
        list_frame = ctk.CTkFrame(self.history_frame, corner_radius=15, fg_color="white")
        list_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        
        columns = ("订单号", "桌号", "套餐", "人数", "开始时间", "结束时间", "时长", "金额", "状态")
        self.history_tree = ctk.CTkScrollableFrame(list_frame)
        self.history_tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        
    def _setup_settings(self):
        self.settings_frame.grid_rowconfigure(0, weight=1)
        self.settings_frame.grid_columnconfigure(0, weight=1)
        
        content_frame = ctk.CTkFrame(self.settings_frame, corner_radius=15, fg_color="white")
        content_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        title_label = ctk.CTkLabel(content_frame, text="⚙️ 系统设置", font=ctk.CTkFont(size=18, weight="bold"))
        title_label.pack(anchor="w", padx=20, pady=(20, 10))
        
        appearance_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        appearance_frame.pack(fill="x", padx=20, pady=10)
        
        appearance_label = ctk.CTkLabel(appearance_frame, text="主题模式:", font=ctk.CTkFont(size=14))
        appearance_label.pack(side="left")
        
        self.appearance_var = ctk.StringVar(value="light")
        appearance_menu = ctk.CTkOptionMenu(appearance_frame, variable=self.appearance_var,
                                             values=["light", "dark", "system"],
                                             command=self.change_appearance)
        appearance_menu.pack(side="left", padx=10)
        
        reset_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        reset_frame.pack(fill="x", padx=20, pady=20)
        
        reset_label = ctk.CTkLabel(reset_frame, text="重置数据:", font=ctk.CTkFont(size=14))
        reset_label.pack(side="left")
        
        reset_btn = ctk.CTkButton(reset_frame, text="重置所有数据", fg_color="#e74c3c", hover_color="#c0392b",
                                   command=self.reset_data, corner_radius=8, width=120)
        reset_btn.pack(side="left", padx=10)
        
    def show_dashboard(self):
        self.dashboard_frame.pack(fill="both", expand=True)
        self.history_frame.pack_forget()
        self.settings_frame.pack_forget()
        self._update_nav_buttons(self.nav_dashboard)
        
    def show_history(self):
        self.dashboard_frame.pack_forget()
        self.history_frame.pack(fill="both", expand=True)
        self.settings_frame.pack_forget()
        self._update_nav_buttons(self.nav_history)
        self.refresh_history()
        
    def show_settings(self):
        self.dashboard_frame.pack_forget()
        self.history_frame.pack_forget()
        self.settings_frame.pack(fill="both", expand=True)
        self._update_nav_buttons(self.nav_settings)
        
    def _update_nav_buttons(self, active_btn):
        for btn in [self.nav_dashboard, self.nav_history, self.nav_settings]:
            if btn == active_btn:
                btn.configure(fg_color=("#3b8ed0", "#1f6aa5"))
            else:
                btn.configure(fg_color=("gray75", "gray30"))
                
    def change_appearance(self, mode):
        ctk.set_appearance_mode(mode)
        
    def reset_data(self):
        if messagebox.askyesno("确认重置", "确定要重置所有数据吗？这将清除所有订单信息。"):
            self.tables = generate_test_data()
            self.orders = []
            self.completed_orders = []
            self._save_data()
            self.refresh_ui()
            messagebox.showinfo("重置完成", "数据已重置为测试数据")
            
    def refresh_ui(self):
        self._refresh_stats()
        self._refresh_tables()
        
    def _refresh_stats(self):
        today = datetime.now().date()
        today_income = sum(o.total_amount for o in self.completed_orders 
                          if o.end_time and o.end_time.date() == today)
        
        in_use = sum(1 for t in self.tables if t.status in ["occupied", "pending"])
        total = len(self.tables)
        pending = sum(1 for t in self.tables if t.status == "pending")
        
        self.stat_income.set_value(f"¥{today_income:.2f}")
        self.stat_in_use.set_value(f"{in_use}/{total}")
        self.stat_pending.set_value(str(pending))
        
    def _refresh_tables(self):
        for widget in self.tables_frame.winfo_children():
            widget.destroy()
            
        row, col = 0, 0
        max_cols = 3
        
        for table in self.tables:
            card = TableCard(self.tables_frame, table, self)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
                
        for i in range(max_cols):
            self.tables_frame.grid_columnconfigure(i, weight=1)
            
    def refresh_history(self):
        for widget in self.history_tree.winfo_children():
            widget.destroy()
            
        headers = ["订单号", "桌号", "套餐", "人数", "开始时间", "结束时间", "时长", "金额", "状态"]
        header_frame = ctk.CTkFrame(self.history_tree, fg_color="#e0e0e0", corner_radius=5)
        header_frame.pack(fill="x", pady=(0, 5))
        
        for header in headers:
            lbl = ctk.CTkLabel(header_frame, text=header, font=ctk.CTkFont(weight="bold"))
            lbl.pack(side="left", padx=5, expand=True, fill="x")
            
        for order in reversed(self.completed_orders):
            row_frame = ctk.CTkFrame(self.history_tree, fg_color="white", corner_radius=5)
            row_frame.pack(fill="x", pady=2)
            
            values = [
                order.order_id,
                f"桌{order.table_number}",
                order.package.name if order.package else "-",
                str(order.people_count),
                format_time(order.start_time),
                format_time(order.end_time) if order.end_time else "-",
                format_duration(order.duration),
                f"¥{order.total_amount:.2f}",
                order.status
            ]
            
            for value in values:
                lbl = ctk.CTkLabel(row_frame, text=value)
                lbl.pack(side="left", padx=5, expand=True, fill="x")
                
    def search_orders(self):
        search_term = self.search_entry.get().strip().lower()
        if not search_term:
            self.refresh_history()
            return
            
        for widget in self.history_tree.winfo_children():
            widget.destroy()
            
        headers = ["订单号", "桌号", "套餐", "人数", "开始时间", "结束时间", "时长", "金额", "状态"]
        header_frame = ctk.CTkFrame(self.history_tree, fg_color="#e0e0e0", corner_radius=5)
        header_frame.pack(fill="x", pady=(0, 5))
        
        for header in headers:
            lbl = ctk.CTkLabel(header_frame, text=header, font=ctk.CTkFont(weight="bold"))
            lbl.pack(side="left", padx=5, expand=True, fill="x")
            
        for order in reversed(self.completed_orders):
            if (search_term in str(order.order_id).lower() or
                search_term in str(order.table_number).lower() or
                (order.package and search_term in order.package.name.lower())):
                
                row_frame = ctk.CTkFrame(self.history_tree, fg_color="white", corner_radius=5)
                row_frame.pack(fill="x", pady=2)
                
                values = [
                    order.order_id,
                    f"桌{order.table_number}",
                    order.package.name if order.package else "-",
                    str(order.people_count),
                    format_time(order.start_time),
                    format_time(order.end_time) if order.end_time else "-",
                    format_duration(order.duration),
                    f"¥{order.total_amount:.2f}",
                    order.status
                ]
                
                for value in values:
                    lbl = ctk.CTkLabel(row_frame, text=value)
                    lbl.pack(side="left", padx=5, expand=True, fill="x")
                    
    def open_table(self, table_number):
        table = next((t for t in self.tables if t.table_number == table_number), None)
        if not table or table.status != "available":
            return
            
        ModalDialog(self, "开台", "open_table", table)
        
    def add_time(self, table_number):
        table = next((t for t in self.tables if t.table_number == table_number), None)
        if not table or table.status not in ["occupied", "pending"]:
            return
            
        ModalDialog(self, "续时", "add_time", table)
        
    def checkout(self, table_number):
        table = next((t for t in self.tables if t.table_number == table_number), None)
        if not table or table.status not in ["occupied", "pending"]:
            return
            
        ModalDialog(self, "结账", "checkout", table)
        
    def mark_cleaned(self, table_number):
        table = next((t for t in self.tables if t.table_number == table_number), None)
        if not table or table.status != "cleaning":
            return
            
        table.status = "available"
        self._save_data()
        self.refresh_ui()
        
    def _save_data(self):
        data = {
            "tables": [t.to_dict() for t in self.tables],
            "completed_orders": [o.to_dict() for o in self.completed_orders]
        }
        try:
            with open("game_store_data.json", "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, default=str)
        except Exception as e:
            print(f"保存数据失败: {e}")
            
    def _load_data(self):
        if not os.path.exists("game_store_data.json"):
            return
            
        try:
            with open("game_store_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                
            self.tables = [Table.from_dict(t) for t in data.get("tables", [])]
            self.completed_orders = [Order.from_dict(o) for o in data.get("completed_orders", [])]
        except Exception as e:
            print(f"加载数据失败: {e}")
            self.tables = generate_test_data()
            
if __name__ == "__main__":
    app = BoardGameStoreApp()
    app.mainloop()
