import customtkinter as ctk
import cv2
import numpy as np
from PIL import Image
from tkinter import messagebox
from theme import Theme


class BasicTab:
    def __init__(self, app, frame):
        self.app = app  # 取得主程式的控制權
        self.frame = frame
        self.setup_ui()

    def setup_ui(self):
        ctk.CTkLabel(self.frame, text="色彩轉換", font=(Theme.FONT, 16, "bold"), text_color=Theme.TEXT_WHITE).pack(
            pady=10)

        # 建立按鈕
        self.btn(self.frame, "轉灰階 (Grayscale)", self.to_gray).pack(pady=8, fill="x")
        self.btn(self.frame, "轉純黑白 (Threshold)", self.to_bw).pack(pady=8, fill="x")
        self.btn(self.frame, "轉調色盤 (Palette)", self.to_palette).pack(pady=8, fill="x")

    def btn(self, parent, text, cmd):
        return ctk.CTkButton(parent, text=text, command=cmd, fg_color=Theme.BTN_ACTION,
                             hover_color=Theme.BTN_ACTION_HOVER, font=(Theme.FONT, 13))


    def to_gray(self):
        if self.app.original_image is None: return messagebox.showwarning("警告", "請先載入圖片")
        self.app.processed_image = cv2.cvtColor(self.app.original_image, cv2.COLOR_BGR2GRAY)
        self.app.show_image(self.app.processed_image)

    def to_bw(self):
        if self.app.original_image is None: return messagebox.showwarning("警告", "請先載入圖片")
        gray = cv2.cvtColor(self.app.original_image, cv2.COLOR_BGR2GRAY)
        _, output = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        self.app.processed_image = output
        self.app.show_image(self.app.processed_image)

    def to_palette(self):
        if self.app.original_image is None: return messagebox.showwarning("警告", "請先載入圖片")
        img_rgb = cv2.cvtColor(self.app.original_image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(img_rgb).convert("P", palette=Image.ADAPTIVE, colors=256)
        self.app.processed_image = cv2.cvtColor(np.array(pil_image.convert("RGB")), cv2.COLOR_RGB2BGR)
        self.app.show_image(self.app.processed_image)