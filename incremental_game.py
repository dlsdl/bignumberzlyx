import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from BigNumber import BigNumber
import threading
import time

class IncrementalGame:
    def __init__(self, root):
        self.root = root
        self.root.title("大数值增量游戏")
        self.root.geometry("800x600")
        
        # 游戏数据
        self.points = BigNumber(0, 0)  # 当前点数
        self.level = 0  # 当前等级
        self.max_level = 1000  # 最大等级
        self.base_points_per_second = BigNumber(0, 0)  # 基础每秒点数
        self.points_per_second = BigNumber(0, 0)  # 实际每秒点数
        
        # 自动保存设置
        self.auto_save_interval = 30  # 自动保存间隔（秒）
        self.last_save_time = time.time()
        
        # 游戏运行状态
        self.running = False
        self.game_thread = None
        
        # 创建界面
        self.create_ui()
        
        # 加载存档
        self.load_game()
        
        # 开始游戏循环
        self.start_game_loop()
    
    def create_ui(self):
        # 创建标签页
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 游戏界面
        self.game_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.game_frame, text="游戏")
        
        # 存档界面
        self.save_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.save_frame, text="存档")
        
        # 创建游戏界面内容
        self.create_game_ui()
        
        # 创建存档界面内容
        self.create_save_ui()
    
    def create_game_ui(self):
        # 点数显示
        self.points_label = ttk.Label(self.game_frame, text="点数: 0", font=("Arial", 16))
        self.points_label.pack(pady=20)
        
        # 每秒点数显示
        self.pps_label = ttk.Label(self.game_frame, text="每秒点数: 1", font=("Arial", 12))
        self.pps_label.pack(pady=10)
        
        # 等级显示
        self.level_label = ttk.Label(self.game_frame, text="等级: 0/1000", font=("Arial", 12))
        self.level_label.pack(pady=10)
        
        # 升级按钮
        self.upgrade_button = ttk.Button(self.game_frame, text="升级 (消耗: 10点)", command=self.upgrade)
        self.upgrade_button.pack(pady=20)
        
        # 手动收集点数按钮
        self.collect_button = ttk.Button(self.game_frame, text="收集点数", command=self.collect_points)
        self.collect_button.pack(pady=10)
        
        # 游戏控制按钮
        control_frame = ttk.Frame(self.game_frame)
        control_frame.pack(pady=20)
        
        self.start_button = ttk.Button(control_frame, text="开始", command=self.start_game)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(control_frame, text="暂停", command=self.stop_game)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        # 状态标签
        self.status_label = ttk.Label(self.game_frame, text="游戏已暂停", font=("Arial", 10))
        self.status_label.pack(pady=10)
    
    def create_save_ui(self):
        # 存档操作按钮
        save_button_frame = ttk.Frame(self.save_frame)
        save_button_frame.pack(pady=20)
        
        self.manual_save_button = ttk.Button(save_button_frame, text="手动保存", command=self.save_game)
        self.manual_save_button.pack(side=tk.LEFT, padx=5)
        
        self.load_button = ttk.Button(save_button_frame, text="加载存档", command=self.load_game)
        self.load_button.pack(side=tk.LEFT, padx=5)
        
        self.reset_button = ttk.Button(save_button_frame, text="重置游戏", command=self.reset_game)
        self.reset_button.pack(side=tk.LEFT, padx=5)
        
        # 存档信息显示
        self.save_info_label = ttk.Label(self.save_frame, text="暂无存档信息", font=("Arial", 10))
        self.save_info_label.pack(pady=20)
        
        # 存档文件列表
        ttk.Label(self.save_frame, text="存档文件列表:", font=("Arial", 12)).pack(pady=10)
        
        self.save_listbox = tk.Listbox(self.save_frame, height=10)
        self.save_listbox.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 刷新存档列表按钮
        self.refresh_button = ttk.Button(self.save_frame, text="刷新列表", command=self.refresh_save_list)
        self.refresh_button.pack(pady=10)
        
        # 初始化存档列表
        self.refresh_save_list()
    
    def update_display(self):
        """更新界面显示"""
        self.points_label.config(text=f"点数: {self.points}")
        self.pps_label.config(text=f"每秒点数: {self.points_per_second}")
        self.level_label.config(text=f"等级: {self.level}/{self.max_level}")
        
        # 更新升级按钮的消耗显示
        upgrade_cost = self.calculate_upgrade_cost()
        self.upgrade_button.config(text=f"升级 (消耗: {upgrade_cost}点)")
        
        # 更新存档信息
        self.update_save_info()
    
    def calculate_upgrade_cost(self):
        """计算升级消耗"""
        # 简单的升级消耗公式：
        return BigNumber(1.15 ** self.level * 10, 0)
    
    def calculate_points_per_second(self):
        """计算每秒点数"""
        # 基础值
        pps = BigNumber(self.base_points_per_second.coefficient, self.base_points_per_second.exponent)
        
        # 每1级增加1点/秒
        level_bonus = BigNumber(self.level, 0)
        pps = pps + level_bonus
        
        # 每10级乘以2
        tens_multiplier = 2 ** (self.level // 10)
        if tens_multiplier > 1:
            pps = pps * BigNumber(tens_multiplier, 0)
        
        # 每100级变为平方
        hundreds_bonus = self.level // 100
        if hundreds_bonus >= 1:
            # 应用平方效果
            pps = pps ** BigNumber(1+hundreds_bonus*0.1,0)
        
        return pps
    
    def upgrade(self):
        """升级"""
        if self.level >= self.max_level:
            return
        
        upgrade_cost = self.calculate_upgrade_cost()
        
        if self.points >= upgrade_cost:

            self.level += 1
            self.points_per_second = self.calculate_points_per_second()
            self.update_display()
        else:
            return
    
    def collect_points(self):
        """手动收集点数"""
        self.points = self.points + BigNumber(1, 0)
        self.update_display()
    
    def start_game(self):
        """开始游戏"""
        if not self.running:
            self.running = True
            self.status_label.config(text="游戏运行中")
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
    
    def stop_game(self):
        """暂停游戏"""
        if self.running:
            self.running = False
            self.status_label.config(text="游戏已暂停")
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
    
    def game_loop(self):
        """游戏主循环"""
        last_time = time.time()
        
        while True:
            if self.running:
                current_time = time.time()
                delta_time = current_time - last_time
                last_time = current_time
                
                # 生成点数
                points_to_add = self.points_per_second * BigNumber(delta_time, 0)
                self.points = self.points + points_to_add
                
                # 更新显示
                self.update_display()
                
                # 自动保存检查
                if current_time - self.last_save_time >= self.auto_save_interval:
                    self.save_game()
                    self.last_save_time = current_time
            
            time.sleep(0.1)  # 100ms更新一次
    
    def start_game_loop(self):
        """启动游戏循环线程"""
        self.game_thread = threading.Thread(target=self.game_loop, daemon=True)
        self.game_thread.start()
    
    def save_game(self):
        """保存游戏"""
        save_data = {
            "points": {
                "coefficient": self.points.coefficient,
                "exponent": self.points.exponent
            },
            "level": self.level,
            "last_save": time.time()
        }
        
        # 创建存档目录
        save_dir = "saves"
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
        
        # 保存文件
        save_file = os.path.join(save_dir, f"save_{int(time.time())}.json")
        with open(save_file, "w") as f:
            json.dump(save_data, f)
        
        # 更新界面
        self.update_save_info()
        self.refresh_save_list()
        
        print(f"游戏已保存到: {save_file}")
    
    def load_game(self):
        """加载游戏"""
        save_dir = "saves"
        if not os.path.exists(save_dir):
            return
        
        # 查找最新的存档文件
        save_files = [f for f in os.listdir(save_dir) if f.endswith(".json")]
        if not save_files:
            return
        
        # 按修改时间排序，获取最新的
        save_files.sort(key=lambda x: os.path.getmtime(os.path.join(save_dir, x)), reverse=True)
        latest_save = save_files[0]
        
        try:
            with open(os.path.join(save_dir, latest_save), "r") as f:
                save_data = json.load(f)
            
            # 恢复数据
            self.points = BigNumber(
                save_data["points"]["coefficient"],
                save_data["points"]["exponent"]
            )
            self.level = save_data["level"]
            self.points_per_second = self.calculate_points_per_second()
            
            # 更新界面
            self.update_display()
            self.update_save_info()
            
            print(f"已加载存档: {latest_save}")
        except Exception as e:
            messagebox.showerror("错误", f"加载存档失败: {str(e)}")
    
    def reset_game(self):
        """重置游戏"""
        if messagebox.askyesno("确认", "确定要重置游戏吗？所有进度将丢失。"):
            self.points = BigNumber(0, 0)
            self.level = 0
            self.points_per_second = self.calculate_points_per_second()
            self.update_display()
            print("游戏已重置")
    
    def update_save_info(self):
        """更新存档信息显示"""
        save_dir = "saves"
        if os.path.exists(save_dir):
            save_files = [f for f in os.listdir(save_dir) if f.endswith(".json")]
            if save_files:
                latest_save = max(save_files, key=lambda x: os.path.getmtime(os.path.join(save_dir, x)))
                save_time = time.ctime(os.path.getmtime(os.path.join(save_dir, latest_save)))
                self.save_info_label.config(text=f"最新存档: {latest_save}\n存档时间: {save_time}")
                return
        
        self.save_info_label.config(text="暂无存档信息")
    
    def refresh_save_list(self):
        """刷新存档列表"""
        self.save_listbox.delete(0, tk.END)
        
        save_dir = "saves"
        if os.path.exists(save_dir):
            save_files = [f for f in os.listdir(save_dir) if f.endswith(".json")]
            save_files.sort(key=lambda x: os.path.getmtime(os.path.join(save_dir, x)), reverse=True)
            
            for save_file in save_files:
                save_time = time.ctime(os.path.getmtime(os.path.join(save_dir, save_file)))
                self.save_listbox.insert(tk.END, f"{save_file} ({save_time})")

def main():
    root = tk.Tk()
    app = IncrementalGame(root)
    root.mainloop()

if __name__ == "__main__":
    main()