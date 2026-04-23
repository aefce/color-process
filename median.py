import customtkinter as ctk
import cv2
from theme import Theme


class MedianTab:
    def __init__(self, app, frame):
        self.app = app
        self.frame = frame
        self.setup_ui()

    def setup_ui(self):
        ctk.CTkLabel(self.frame, text="雜訊去除", font=(Theme.FONT, 16, "bold"), text_color=Theme.TEXT_WHITE).pack(
            pady=10)

        self.entry = ctk.CTkEntry(self.frame, placeholder_text="Mask (奇數)", fg_color=Theme.BG_CARD,
                                  border_color=Theme.BTN_ACTION)
        self.entry.insert(0, "3")
        self.entry.pack(pady=10, fill="x")

        ctk.CTkButton(self.frame, text="⚡ 執行中值濾波", command=self.apply, fg_color=Theme.BTN_SUCCESS,
                      hover_color=Theme.BTN_SUCCESS_HOVER, font=(Theme.FONT, 13)).pack(pady=10, fill="x")

    def apply(self):
        if self.app.original_image is None: return
        try:
            k = int(self.entry.get())
            if k % 2 == 0: k += 1
            self.app.processed_image = cv2.medianBlur(self.app.original_image, k)
            self.app.show_image(self.app.processed_image)
        except:
            pass