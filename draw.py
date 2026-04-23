import customtkinter as ctk
import cv2
import numpy as np
from tkinter.colorchooser import askcolor
from theme import Theme


class DrawTab:
    def __init__(self, app, frame):
        self.app = app
        self.frame = frame

        self.is_drawing = False
        self.start_point = (0, 0)
        self.current_color = (0, 0, 255)  # 紅色
        self.temp_image = None

        # [新增] 歷史紀錄
        self.history = []
        self.max_history = 10

        self.setup_ui()

    def setup_ui(self):
        ctk.CTkLabel(self.frame, text="畫筆工具", font=(Theme.FONT, 16, "bold"), text_color=Theme.TEXT_WHITE).pack(
            pady=5)


        ctk.CTkButton(self.frame, text="↩️ 上一步 (Undo)", command=self.undo,
                      fg_color="#555", hover_color="#333", font=(Theme.FONT, 13)).pack(pady=5, fill="x")


        self.shape_var = ctk.StringVar(value="Pen")
        ctk.CTkSegmentedButton(self.frame, values=["Pen", "Line", "Rect", "Circle"], variable=self.shape_var,
                               selected_color=Theme.BTN_ACTION).pack(pady=5, padx=5, fill="x")


        ctk.CTkLabel(self.frame, text="粗細:", text_color=Theme.TEXT_GRAY).pack(pady=(5, 0))
        self.slider_size = ctk.CTkSlider(self.frame, from_=1, to=20, number_of_steps=19)
        self.slider_size.set(3)
        self.slider_size.pack(pady=5, fill="x")


        color_frame = ctk.CTkFrame(self.frame, fg_color="transparent")
        color_frame.pack(fill="x", pady=5)
        colors = [("#FF0000", (0, 0, 255)), ("#00FF00", (0, 255, 0)), ("#0000FF", (255, 0, 0)),
                  ("#FFFF00", (0, 255, 255)), ("#FFFFFF", (255, 255, 255))]
        for i, (hex_c, bgr) in enumerate(colors):
            ctk.CTkButton(color_frame, text="", width=30, height=30, fg_color=hex_c, hover_color=hex_c,
                          command=lambda c=bgr: self.set_color(c)).grid(row=0, column=i, padx=2)

        ctk.CTkButton(self.frame, text="🎨 自訂顏色", command=self.pick_color, height=25, fg_color="#333").pack(pady=5,
                                                                                                               fill="x")


    def undo(self):
        if not self.history: return

        self.app.processed_image = self.history.pop()
        self.app.show_image(self.app.processed_image)

    def save_state(self):
        if self.app.processed_image is None: return

        self.history.append(self.app.processed_image.copy())
        if len(self.history) > self.max_history: self.history.pop(0)


    def get_real_coords(self, event):

        scale = getattr(self.app, 'img_scale', 1.0)
        h, w = self.app.processed_image.shape[:2]

        # 換算
        x = int(event.x / scale)
        y = int(event.y / scale)


        x = max(0, min(x, w - 1))
        y = max(0, min(y, h - 1))

        return (x, y)

    # --- 滑鼠事件 ---
    def set_color(self, c):
        self.current_color = c

    def pick_color(self):
        c = askcolor()
        if c[0]: self.current_color = (int(c[0][2]), int(c[0][1]), int(c[0][0]))

    def on_mouse_down(self, event):
        if self.app.processed_image is None: return
        self.save_state()
        self.is_drawing = True
        self.start_point = self.get_real_coords(event)

        if self.shape_var.get() != "Pen":
            self.temp_image = self.app.processed_image.copy()

    def on_mouse_drag(self, event):
        if not self.is_drawing: return
        real_pt = self.get_real_coords(event)
        thick = int(self.slider_size.get())
        mode = self.shape_var.get()

        if mode == "Pen":
            cv2.line(self.app.processed_image, self.start_point, real_pt, self.current_color, thick)
            self.start_point = real_pt  # 更新起點，實現連續繪製
            self.app.show_image(self.app.processed_image)
        else:
            # 預覽 (畫在暫存圖上)
            prev = self.temp_image.copy()
            if mode == "Line":
                cv2.line(prev, self.start_point, real_pt, self.current_color, thick)
            elif mode == "Rect":
                cv2.rectangle(prev, self.start_point, real_pt, self.current_color, thick)
            elif mode == "Circle":
                r = int(np.sqrt((real_pt[0] - self.start_point[0]) ** 2 + (real_pt[1] - self.start_point[1]) ** 2))
                cv2.circle(prev, self.start_point, r, self.current_color, thick)
            self.app.show_image(prev)

    def on_mouse_up(self, event):
        if not self.is_drawing: return
        self.is_drawing = False


        mode = self.shape_var.get()
        if mode != "Pen" and self.temp_image is not None:
            real_pt = self.get_real_coords(event)
            thick = int(self.slider_size.get())

            if mode == "Line":
                cv2.line(self.app.processed_image, self.start_point, real_pt, self.current_color, thick)
            elif mode == "Rect":
                cv2.rectangle(self.app.processed_image, self.start_point, real_pt, self.current_color, thick)
            elif mode == "Circle":
                r = int(np.sqrt((real_pt[0] - self.start_point[0]) ** 2 + (real_pt[1] - self.start_point[1]) ** 2))
                cv2.circle(self.app.processed_image, self.start_point, r, self.current_color, thick)

            self.app.show_image(self.app.processed_image)
            self.temp_image = None