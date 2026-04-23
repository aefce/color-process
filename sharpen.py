import customtkinter as ctk
import cv2
import numpy as np
from theme import Theme


class SharpenTab:
    def __init__(self, app, frame):
        self.app = app
        self.frame = frame
        self.setup_ui()

    def setup_ui(self):
        # 標題
        ctk.CTkLabel(self.frame, text="銳利化 (拉普拉斯)", font=(Theme.FONT, 16, "bold"),
                     text_color=Theme.TEXT_WHITE).pack(pady=10)

        # 按鈕 1: 標準銳利化
        ctk.CTkButton(self.frame, text="標準銳利化 (Standard)", command=self.apply_standard,
                      fg_color=Theme.BTN_ACTION, hover_color=Theme.BTN_ACTION_HOVER, font=(Theme.FONT, 13)).pack(pady=8,
                                                                                                                 fill="x")

        # 按鈕 2: 強力銳利化
        ctk.CTkButton(self.frame, text="強力銳利化 (Strong)", command=self.apply_strong,
                      fg_color=Theme.BTN_ACTION, hover_color=Theme.BTN_ACTION_HOVER, font=(Theme.FONT, 13)).pack(pady=8,
                                                                                                                 fill="x")

        # 分隔線
        ctk.CTkFrame(self.frame, height=2, fg_color=Theme.BG_CARD).pack(fill="x", pady=15)

        # 按鈕 3: 僅顯示邊緣 (教學用)
        ctk.CTkButton(self.frame, text="🔍 僅顯示邊緣 (Laplacian)", command=self.show_edges,
                      fg_color="#555555", hover_color="#333333", font=(Theme.FONT, 13)).pack(pady=10, fill="x")


        ctk.CTkLabel(self.frame, text="原理: 原圖 - 拉普拉斯算子\n= 邊緣增強", text_color=Theme.TEXT_GRAY,
                     font=("Arial", 11)).pack(pady=10)

    def apply_standard(self):
        """
        標準銳利化 (4-鄰域拉普拉斯)
        Kernel:
        0 0 0      0  -1  0      0 -1  0
        0 1 0 +   -1  4  -1  =  -1  5 -1
        0 0 0      0  -1  0      0 -1  0
        """
        if self.app.original_image is None: return
        # 定義卷積核 (Kernel)
        kernel = np.array([[0, -1, 0],
                           [-1, 5, -1],
                           [0, -1, 0]])

        self.app.processed_image = cv2.filter2D(self.app.original_image, -1, kernel)
        self.app.show_image(self.app.processed_image)

    def apply_strong(self):
        """
        強力銳利化 (8-鄰域拉普拉斯)
        Kernel:
        0 0 0     -1  -1  -1      -1 -1  -1
        0 1 0 +   -1   8  -1  =   -1  9  -1
        0 0 0     -1  -1  -1      -1 -1  -1
        """
        if self.app.original_image is None: return
        kernel = np.array([[-1, -1, -1],
                           [-1, 9, -1],
                           [-1, -1, -1]])
        self.app.processed_image = cv2.filter2D(self.app.original_image, -1, kernel)
        self.app.show_image(self.app.processed_image)

    def show_edges(self):
        """
        僅顯示拉普拉斯運算後的結果 (邊緣圖)
        """
        if self.app.original_image is None: return

        # 轉為灰階計算比較準確
        gray = cv2.cvtColor(self.app.original_image, cv2.COLOR_BGR2GRAY)

        # 計算拉普拉斯 (使用 CV_64F 防止負數截斷)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)

        # 取絕對值並轉回 uint8
        laplacian_abs = cv2.convertScaleAbs(laplacian)

        self.app.processed_image = laplacian_abs
        self.app.show_image(self.app.processed_image)