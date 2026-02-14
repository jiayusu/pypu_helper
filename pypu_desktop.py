#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
便便小助手噗噗 - 力扣日历热力图版
颜色深浅显示活跃度
"""

import tkinter as tk
from tkinter import messagebox, Toplevel
import json
import os
import time
from datetime import datetime, timedelta

# 文件路径
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pypu_data.json')

# 马卡龙配色
COLORS = {
    'bg': '#FFF8F0',
    'bg_card': '#FFF0F5',
    'primary': '#FFB6C1',
    'primary_dark': '#FF91A4',
    'secondary': '#98D8C8',
    'secondary_dark': '#7FCDBB',
    'accent': '#FFE4B5',
    'text': '#5D4037',
    'text_light': '#8D6E63',
    'white': '#FFFFFF',
    'border': '#F8BBD9',
    # 热力图颜色 - 同一粉色系，深浅明显变化
    'heat0': '#F5F0F0',           # 0次 - 很浅的粉白
    'heat1': '#FFE4E9',           # 1次 - 浅粉
    'heat2': '#FFC4D1',           # 2次 - 中浅粉
    'heat3': '#FF9EAF',           # 3次 - 中粉
    'heat4': '#FF6B8A',           # 4次+ - 深粉
}

# 热力图颜色数组
HEAT_COLORS = [COLORS['heat0'], COLORS['heat1'], COLORS['heat2'], COLORS['heat3'], COLORS['heat4']]

FONTS = {
    'date_big': ('Arial Rounded MT Bold', 56, 'bold'),
    'title': ('微软雅黑', 14, 'bold'),
    'quote': ('微软雅黑', 11),
    'small': ('微软雅黑', 9),
    'tiny': ('微软雅黑', 7),
    'emoji_big': ('Segoe UI Emoji', 48),
    'emoji_med': ('Segoe UI Emoji', 28),
    'emoji_small': ('Segoe UI Emoji', 14),
    'timer': ('Courier New', 36, 'bold'),
    'button': ('微软雅黑', 13, 'bold'),
}

DAILY_QUOTES = [
    "💩 通畅，是今日最好的开场白~",
    "🌸 人生就像上厕所，有时候需要耐心等待",
    "✨ 每一坨便便，都是身体的告别信",
    "🍑 今日宜：放空自己",
    "💨 肠道通畅，万事顺遂",
    "🌟 懂得等待的人，肠道都不会太差",
    "🚀 今日屎命必达！",
    "🌈 生命不息，蹲厕不止",
    "💕 有一种幸福，叫一泻千里",
    "🎀 今日宜：卸下负担",
    "💖 便便自由，人生自由",
    "🌺 蹲下去是过程，站起来是结果",
    "🍃 肠道动，全身轻",
    "⭐ 今日宜：一鼓作气",
    "💝 有些告别，值得纪念",
    "🌷 通畅的人生，不需要解释",
    "🌙 蹲厕如人生，急不得",
    "☁️ 今日宜：轻装上阵",
    "🌻 好的开始，从清空开始",
    "✨ 身体轻盈，灵魂才自由",
]

CHARACTERS = {
    'happy': {'emoji': '💩', 'name': '开心噗噗', 'color': '#C8E6C9', 'desc': '畅通无阻！'},
    'smooth': {'emoji': '🌟', 'name': '顺畅之星', 'color': '#FFE4B5', 'desc': '完美体验~'},
    'struggle': {'emoji': '😤', 'name': '努力噗噗', 'color': '#FFCCBC', 'desc': '有点费劲'},
    'relief': {'emoji': '😌', 'name': '舒爽噗噗', 'color': '#B3E5FC', 'desc': '一身轻松！'},
    'quick': {'emoji': '⚡', 'name': '神速噗噗', 'color': '#FFF9C4', 'desc': '风驰电掣！'},
}


class PypuCalendar:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title('噗噗日历')
        
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.98)
        
        # 尺寸
        self.COLLAPSED_W = 75
        self.COLLAPSED_H = 110
        self.WIDTH = 520  # 加宽以容纳全年热力图
        self.HEIGHT = 400
        
        # 状态
        self.is_expanded = False
        self.is_pinned = False
        self.is_pooping = False
        self.start_time = None
        self.timer_id = None
        self.selected_date = datetime.now().date()
        self.today = datetime.now().date()
        self.today_quote = self.get_daily_quote()
        
        # 数据
        self.records = self.load_data()
        
        # 位置
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.pos_x = screen_w - self.WIDTH - 30
        self.pos_y = screen_h - self.HEIGHT - 50
        
        # 创建UI
        self.create_collapsed_ui()
        self.create_expanded_ui()
        
        self.show_collapsed()
        
    def get_daily_quote(self):
        day_of_year = self.today.timetuple().tm_yday
        return DAILY_QUOTES[day_of_year % len(DAILY_QUOTES)]
        
    def create_collapsed_ui(self):
        self.collapsed_frame = tk.Frame(self.root, bg=COLORS['bg'])
        
        border = tk.Frame(self.collapsed_frame, bg=COLORS['border'], padx=2, pady=2)
        border.pack(fill='both', expand=True)
        
        content = tk.Frame(border, bg=COLORS['bg'])
        content.pack(fill='both', expand=True)
        
        self.col_month = tk.Label(content, text=f'{self.today.month}月',
                                 bg=COLORS['bg'], fg=COLORS['text_light'], font=FONTS['small'])
        self.col_month.pack(pady=(8, 2))
        
        self.col_day = tk.Label(content, text=str(self.today.day),
                               bg=COLORS['bg'], fg=COLORS['primary_dark'], font=FONTS['date_big'])
        self.col_day.pack(expand=True)
        
        weekdays = ['一', '二', '三', '四', '五', '六', '日']
        self.col_week = tk.Label(content, text=f'周{weekdays[self.today.weekday()]}',
                                bg=COLORS['bg'], fg=COLORS['text_light'], font=FONTS['tiny'])
        self.col_week.pack(pady=(2, 8))
        
        self.col_dot = tk.Label(content, text='●', bg=COLORS['bg'], fg=COLORS['accent'], font=('', 10))
        
        self.collapsed_frame.bind('<Enter>', lambda e: self.expand())
        self.collapsed_frame.bind('<Button-1>', self.start_drag)
        self.collapsed_frame.bind('<B1-Motion>', self.do_drag_collapsed)
        
    def create_expanded_ui(self):
        self.expanded_frame = tk.Frame(self.root, bg=COLORS['bg'])
        
        outer = tk.Frame(self.expanded_frame, bg=COLORS['border'], padx=3, pady=3)
        outer.pack(fill='both', expand=True, padx=2, pady=2)
        
        inner = tk.Frame(outer, bg=COLORS['bg'])
        inner.pack(fill='both', expand=True)
        
        main = tk.Frame(inner, bg=COLORS['bg'])
        main.pack(fill='both', expand=True, padx=10, pady=10)
        
        # ========== 顶部标题栏 ==========
        header = tk.Frame(main, bg=COLORS['bg'])
        header.pack(fill='x')
        
        tk.Label(header, text='💩 噗噗日历', bg=COLORS['bg'],
                fg=COLORS['text'], font=FONTS['title']).pack(side='left')
        
        btn_frame = tk.Frame(header, bg=COLORS['bg'])
        btn_frame.pack(side='right')
        
        self.pin_btn = tk.Label(btn_frame, text='📌', bg=COLORS['bg'],
                               font=FONTS['emoji_small'], cursor='hand2')
        self.pin_btn.pack(side='left', padx=3)
        self.pin_btn.bind('<Button-1>', lambda e: self.toggle_pin())
        
        tk.Label(btn_frame, text='×', bg=COLORS['bg'], fg=COLORS['text_light'],
                font=('Arial', 16), cursor='hand2').pack(side='left')
        btn_frame.winfo_children()[-1].bind('<Button-1>', lambda e: self.quit())
        
        # ========== 热力图日历（全年）==========
        tk.Label(main, text='📅 全年记录', bg=COLORS['bg'],
                fg=COLORS['text'], font=FONTS['small']).pack(anchor='w', pady=(5, 5))
        
        # 热力图容器
        heat_frame = tk.Frame(main, bg=COLORS['bg'])
        heat_frame.pack(fill='x', pady=5)
        
        # 月份标签（显示在热力图上方）
        month_frame = tk.Frame(heat_frame, bg=COLORS['bg'])
        month_frame.pack(fill='x', padx=5)
        
        # 创建热力图时一起绘制月份标签
        self.month_frame = month_frame
        
        # 热力图画布（宽度足够显示全年）
        self.heat_canvas = tk.Canvas(heat_frame, bg=COLORS['bg'], height=110, width=480,
                                    highlightthickness=0)
        self.heat_canvas.pack()
        
        self.create_heat_map()
        
        # 图例 - 说明颜色对应的次数
        legend = tk.Frame(main, bg=COLORS['bg'])
        legend.pack(anchor='e', pady=(3, 0))
        
        legend_labels = ['0', '1', '2', '3', '4+']
        for i, (c, label) in enumerate(zip(HEAT_COLORS, legend_labels)):
            frame = tk.Frame(legend, bg=COLORS['bg'])
            frame.pack(side='left', padx=2)
            tk.Label(frame, bg=c, width=2, height=1).pack()
            tk.Label(frame, text=label, bg=COLORS['bg'], fg=COLORS['text_light'],
                    font=FONTS['tiny']).pack()
        
        # ========== 底部：操作按钮 ==========
        tk.Frame(main, bg=COLORS['border'], height=2).pack(fill='x', pady=8)
        
        # 计时器
        self.timer_display = tk.Label(main, text='00:00', bg=COLORS['bg'],
                                     fg=COLORS['text'], font=FONTS['timer'])
        self.timer_display.pack(pady=3)
        
        # 按钮区
        self.big_btn_frame = tk.Frame(main, bg=COLORS['bg'])
        self.big_btn_frame.pack(fill='x', pady=3)
        
        self.start_btn = tk.Button(self.big_btn_frame, text='🚀 开始蹲厕',
                                  bg=COLORS['primary'], fg=COLORS['white'],
                                  font=FONTS['button'], relief='flat', cursor='hand2',
                                  command=self.start_pooping, width=18, height=2)
        self.start_btn.pack()
        
        self.end_btn = tk.Button(self.big_btn_frame, text='✅ 完事啦',
                                bg=COLORS['secondary'], fg=COLORS['text'],
                                font=FONTS['button'], relief='flat', cursor='hand2',
                                command=self.end_pooping, width=18, height=2)
        
        # 绑定拖动事件（标题栏和整个窗口）
        header.bind('<Button-1>', self.start_drag)
        header.bind('<B1-Motion>', self.do_drag)
        
        self.expanded_frame.bind('<Leave>', self.on_leave)
        
    def create_heat_map(self):
        """创建热力图 - 全年52周，带月份标签"""
        self.heat_canvas.delete('all')
        
        # 清空月份标签
        for widget in self.month_frame.winfo_children():
            widget.destroy()
        
        cell_size = 8
        gap = 1
        
        # 显示全年（约52周）
        end_date = self.today
        start_date = end_date - timedelta(days=365)
        
        # 找到起始周日
        current = start_date
        while current.weekday() != 6:  # 6是周日
            current += timedelta(days=1)
        
        col = 0
        shown_months = set()
        while current <= end_date:
            # 检查这一列是否包含新月（周日所在周）
            week_start = current
            week_end = current + timedelta(days=6)
            
            # 添加月份标签（每个月只显示一次）
            for day_offset in range(7):
                check_date = current + timedelta(days=day_offset)
                if check_date.day <= 7 and check_date.month not in shown_months:
                    month_label = f"{check_date.month}月"
                    tk.Label(self.month_frame, text=month_label, bg=COLORS['bg'],
                            fg=COLORS['text_light'], font=FONTS['tiny']).pack(side='left', padx=10)
                    shown_months.add(check_date.month)
                    break
            
            for row in range(7):
                date = current + timedelta(days=row)
                if date > end_date:
                    break
                
                # 基础颜色根据次数
                count = self.get_date_count(date)
                color_idx = min(count, 4)
                color = HEAT_COLORS[color_idx]
                
                # 计算位置
                x = col * (cell_size + gap) + 5
                y = row * (cell_size + gap) + 5
                
                # 绘制填充方块（纯颜色，无边框）
                rect_id = self.heat_canvas.create_rectangle(
                    x, y, x + cell_size, y + cell_size,
                    fill=color, outline='', width=0
                )
                
                # 绑定点击事件
                self.heat_canvas.tag_bind(rect_id, '<Button-1>',
                                         lambda e, d=date: self.select_date(d))
            
            col += 1
            current += timedelta(days=7)
        
        # 调整画布大小以适应内容
        total_width = col * (cell_size + gap) + 10
        self.heat_canvas.config(width=total_width)
            
    def get_date_count(self, date):
        """获取某天的记录数"""
        count = 0
        for r in self.records:
            try:
                record_date = datetime.fromisoformat(r['date']).date()
                if record_date == date:
                    count += 1
            except:
                pass
        return count
        
    def select_date(self, date):
        """选择日期"""
        print(f"[select_date] 选择: {date}")
        self.selected_date = date
        self.create_heat_map()  # 重绘高亮
        
    def on_leave(self, event):
        if not self.is_pinned and self.is_expanded:
            self.root.after(800, self.check_collapse)
            
    def check_collapse(self):
        try:
            x, y = self.root.winfo_pointerxy()
            wx, wy = self.root.winfo_x(), self.root.winfo_y()
            ww, wh = self.root.winfo_width(), self.root.winfo_height()
            if not (wx <= x <= wx+ww and wy <= y <= wy+wh):
                self.collapse()
        except:
            pass
            
    def expand(self):
        if self.is_expanded:
            return
        self.is_expanded = True
        
        self.collapsed_frame.pack_forget()
        self.expanded_frame.pack(fill='both', expand=True)
        
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = min(self.pos_x, screen_w - self.WIDTH - 10)
        y = min(self.pos_y, screen_h - self.HEIGHT - 10)
        
        self.root.geometry(f'{self.WIDTH}x{self.HEIGHT}+{x}+{y}')
        # 展开时刷新热力图
        self.create_heat_map()
        
    def collapse(self):
        if not self.is_expanded:
            return
        self.is_expanded = False
        
        self.expanded_frame.pack_forget()
        self.collapsed_frame.pack(fill='both', expand=True)
        self.root.geometry(f'{self.COLLAPSED_W}x{self.COLLAPSED_H}+{self.pos_x}+{self.pos_y}')
        
    def show_collapsed(self):
        self.expanded_frame.pack_forget()
        self.collapsed_frame.pack(fill='both', expand=True)
        self.root.geometry(f'{self.COLLAPSED_W}x{self.COLLAPSED_H}+{self.pos_x}+{self.pos_y}')
        
    def toggle_pin(self):
        self.is_pinned = not self.is_pinned
        self.pin_btn.config(text='📍' if self.is_pinned else '📌')
        
    def start_drag(self, event):
        self.drag_x = event.x_root
        self.drag_y = event.y_root
        
    def do_drag_collapsed(self, event):
        dx = event.x_root - self.drag_x
        dy = event.y_root - self.drag_y
        self.pos_x += dx
        self.pos_y += dy
        self.drag_x = event.x_root
        self.drag_y = event.y_root
        
        self.root.geometry(f'{self.COLLAPSED_W}x{self.COLLAPSED_H}+{self.pos_x}+{self.pos_y}')
        
    def do_drag(self, event):
        """拖动展开窗口"""
        dx = event.x_root - self.drag_x
        dy = event.y_root - self.drag_y
        self.pos_x += dx
        self.pos_y += dy
        self.drag_x = event.x_root
        self.drag_y = event.y_root
        
        self.root.geometry(f'{self.WIDTH}x{self.HEIGHT}+{self.pos_x}+{self.pos_y}')
        
    def start_pooping(self):
        print(f"[start_pooping] 被调用，is_pooping={self.is_pooping}")
        
        if self.is_pooping:
            print("[start_pooping] 已经在排便中")
            return
            
        self.is_pooping = True
        self.start_time = datetime.now()
        
        print("[start_pooping] 开始计时")
        
        self.col_dot.pack()
        
        self.start_btn.pack_forget()
        self.end_btn.pack()
        
        self.update_timer()
        
    def update_timer(self):
        if not self.is_pooping:
            return
            
        elapsed = datetime.now() - self.start_time
        mins = int(elapsed.total_seconds() // 60)
        secs = int(elapsed.total_seconds() % 60)
        
        self.timer_display.config(text=f'{mins:02d}:{secs:02d}')
        
        self.timer_id = self.root.after(1000, self.update_timer)
            
    def end_pooping(self):
        print(f"[end_pooping] 被调用，is_pooping={self.is_pooping}")
        
        if not self.is_pooping:
            print("[end_pooping] 未在排便中，直接返回")
            return
            
        self.is_pooping = False
        
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()
        
        print(f"[end_pooping] 排便时长: {duration}秒")
        
        self.col_dot.pack_forget()
        
        self.end_btn.pack_forget()
        self.start_btn.pack()
        self.timer_display.config(text='00:00')
        
        print("[end_pooping] 即将显示心情对话框")
        self.show_mood_dialog(duration, end_time)
        
    def show_mood_dialog(self, duration, end_time):
        print("[show_mood_dialog] 开始创建对话框")
        
        dialog = Toplevel(self.root)
        dialog.overrideredirect(True)
        dialog.attributes('-topmost', True)
        dialog.configure(bg=COLORS['bg'])
        
        print("[show_mood_dialog] 对话框基础设置完成")
        
        # 计算位置（窗口正中心）
        x = self.root.winfo_x() + (self.WIDTH - 280) // 2
        y = self.root.winfo_y() + (self.HEIGHT - 380) // 2
        dialog.geometry(f'280x380+{x}+{y}')
        
        print(f"[show_mood_dialog] 位置: {x}, {y}")
        
        # 确保对话框显示
        dialog.deiconify()
        dialog.lift()
        
        print("[show_mood_dialog] 对话框已显示")
        
        tk.Frame(dialog, bg=COLORS['border'], padx=2, pady=2).pack(fill='both', expand=True, padx=2, pady=2)
        content = tk.Frame(dialog.winfo_children()[-1], bg=COLORS['bg'])
        content.pack(fill='both', expand=True, padx=15, pady=15)
        
        tk.Label(content, text='🎉 释放完成！', bg=COLORS['bg'],
                fg=COLORS['text'], font=FONTS['title']).pack(pady=10)
        
        mins = int(duration // 60)
        secs = int(duration % 60)
        time_str = f'{mins}分{secs}秒' if mins > 0 else f'{secs}秒'
        
        tk.Label(content, text=f'用时：{time_str}', bg=COLORS['bg'],
                fg=COLORS['text_light'], font=FONTS['small']).pack()
        
        tk.Frame(content, bg=COLORS['border'], height=2).pack(fill='x', pady=12)
        
        tk.Label(content, text='今天感觉如何？', bg=COLORS['bg'],
                fg=COLORS['text'], font=FONTS['quote']).pack()
        
        selected = tk.StringVar(value='happy')
        moods_frame = tk.Frame(content, bg=COLORS['bg'])
        moods_frame.pack(pady=10)
        
        buttons = {}
        
        def select_mood(mood):
            print(f"[select_mood] 选择: {mood}")
            selected.set(mood)
            for k, b in buttons.items():
                char = CHARACTERS[k]
                if k == mood:
                    # 选中状态：深色边框
                    b.config(bg=char['color'], relief='solid', highlightbackground=COLORS['primary'])
                else:
                    # 未选中：正常
                    b.config(bg=char['color'], relief='flat')
            print(f"[select_mood] 当前选中: {selected.get()}")
                    
        def confirm():
            print(f"[confirm] 被调用，选择的心情: {selected.get()}")
            try:
                self.save_record(duration, end_time, selected.get())
                dialog.destroy()
                print("[confirm] 保存成功，对话框已关闭")
            except Exception as e:
                print(f"[confirm] 保存失败: {e}")
            
        for i, (key, char) in enumerate(CHARACTERS.items()):
            # 使用Button组件，更容易点击
            btn = tk.Button(moods_frame, text=f"{char['emoji']}\n{char['name']}",
                           bg=char['color'], fg=COLORS['text'],
                           font=FONTS['small'], relief='flat',
                           cursor='hand2', width=8, height=3,
                           command=lambda k=key: (print(f"[点击] 选择心情: {k}"), select_mood(k)))
            btn.grid(row=i//3, column=i%3, padx=5, pady=5)
            buttons[key] = btn
            print(f"[show_mood_dialog] 按钮 {key} 创建完成")
            
        select_mood('happy')
        
        print("[show_mood_dialog] 创建确定按钮")
        confirm_btn = tk.Button(content, text='确定 ✓', bg=COLORS['primary'], fg=COLORS['white'],
                 font=FONTS['button'], relief='flat', padx=30, pady=8,
                 command=confirm)
        confirm_btn.pack(pady=12)
        print("[show_mood_dialog] 确定按钮已创建")
        
        # 绑定回车键
        dialog.bind('<Return>', lambda e: confirm())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
        
        print("[show_mood_dialog] 所有内容创建完成")
        
    def save_record(self, duration, end_time, mood):
        # 确保使用今天的日期
        today = datetime.now().date()
        
        record = {
            'id': int(time.time()),
            'date': datetime.now().isoformat(),  # 使用当前时间
            'duration': duration,
            'start_time': self.start_time.strftime('%H:%M'),
            'end_time': end_time.strftime('%H:%M'),
            'mood': mood
        }
        # 添加记录前先打印当前数量
        print(f"[添加前] 记录总数: {len(self.records)}")
        
        self.records.append(record)
        
        print(f"[添加后] 记录总数: {len(self.records)}")
        print(f"[新记录] {record}")
        
        self.save_data()
        
        # 强制更新今天日期并刷新显示
        self.today = today
        self.selected_date = today
        self.create_heat_map()
        
        # 打印调试信息（可以在控制台看到）
        print(f"[保存记录] 今天: {today}, 今日记录数: {self.get_date_count(today)}")
        
    def load_data(self):
        print(f"[加载数据] 文件: {DATA_FILE}")
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"[加载成功] 记录数: {len(data)}")
                return data
            except Exception as e:
                print(f"[加载失败] 错误: {e}")
                return []
        print("[加载数据] 文件不存在，初始化为空")
        return []
    
    def save_data(self):
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=2)
            print(f"[保存成功] 文件: {DATA_FILE}, 记录数: {len(self.records)}")
        except Exception as e:
            print(f"[保存失败] 错误: {e}")
            
    def quit(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        self.root.destroy()
        
    def run(self):
        self.root.mainloop()


def main():
    app = PypuCalendar()
    app.run()


if __name__ == '__main__':
    main()
