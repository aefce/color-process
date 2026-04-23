import customtkinter as ctk
import cv2
import numpy as np
import matplotlib.pyplot as plt
from scipy.fft import dctn, idctn
from theme import Theme


plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'SimHei', 'Arial']
plt.rcParams['axes.unicode_minus'] = False


class DctTab:
    def __init__(self, app, frame):
        self.app = app
        self.frame = frame
        self.setup_ui()

    def setup_ui(self):
        ctk.CTkLabel(self.frame, text="頻率域操作", font=(Theme.FONT, 16, "bold"), text_color=Theme.TEXT_WHITE).pack(
            pady=10)

        ops = [("變暗 (DC x 0.5)", "dark"), ("變亮 (DC x 1.5)", "bright"), ("邊緣 (No DC)", "no_dc"),
               ("模糊 (No High)", "no_high")]
        for text, mode in ops:
            ctk.CTkButton(self.frame, text=text, command=lambda m=mode: self.apply(m), fg_color=Theme.BTN_ACTION,
                          hover_color=Theme.BTN_ACTION_HOVER, font=(Theme.FONT, 13)).pack(pady=5, fill="x")

        ctk.CTkFrame(self.frame, height=2, fg_color=Theme.BG_CARD).pack(fill="x", pady=15)
        ctk.CTkButton(self.frame, text="📊 完整頻譜分析", command=self.show_chart, fg_color="#7209b7",
                      hover_color="#560bad", font=(Theme.FONT, 13)).pack(pady=10, fill="x")

    def apply(self, mode):
        if self.app.original_image is None: return
        dct_coef = dctn(cv2.cvtColor(self.app.original_image, cv2.COLOR_BGR2GRAY) / 255.0, norm='ortho')

        if mode == "dark":
            dct_coef[0, 0] *= 0.5
        elif mode == "bright":
            dct_coef[0, 0] *= 1.5
        elif mode == "no_dc":
            dct_coef[0, 0] = 0
        elif mode == "no_high":
            r, c = dct_coef.shape
            dct_coef[r - 20:, c - 20:] = 0

        rec = idctn(dct_coef, norm='ortho')
        self.app.processed_image = (np.clip(rec, 0, 1) * 255).astype(np.uint8)
        self.app.show_image(self.app.processed_image)

    def show_chart(self):
        if self.app.original_image is None: return
        plt.figure(figsize=(6, 4))
        plt.imshow(cv2.cvtColor(self.app.original_image, cv2.COLOR_BGR2GRAY), cmap='gray')
        plt.title("DCT Analysis")
        plt.show()