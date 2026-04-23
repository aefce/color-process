import customtkinter as ctk
import cv2
from tkinter import simpledialog, messagebox
from PIL import Image
from theme import Theme


class CompareTab:
    def __init__(self, app, frame):
        self.app = app
        self.frame = frame
        self.comparison_list = []
        self.current_size = 300
        self.gallery_refs = []  # 防止圖片回收
        self.setup_ui()

    def setup_ui(self):
        ctk.CTkLabel(self.frame, text="比較模式", font=(Theme.FONT, 16, "bold"), text_color=Theme.TEXT_WHITE).pack(
            pady=5)
        ctk.CTkButton(self.frame, text="👁️ 刷新/檢視", command=self.refresh, fg_color=Theme.BTN_PRIMARY,
                      hover_color=Theme.BTN_PRIMARY_HOVER, font=(Theme.FONT, 13)).pack(pady=10, fill="x")

        self.lbl_size = ctk.CTkLabel(self.frame, text=f"{self.current_size} px", text_color=Theme.BTN_SUCCESS)
        self.lbl_size.pack(pady=(15, 0))

        self.slider = ctk.CTkSlider(self.frame, from_=100, to=600, number_of_steps=50, progress_color=Theme.BTN_ACTION)
        self.slider.set(self.current_size)
        self.slider.pack(pady=5, padx=10, fill="x")
        self.slider.bind("<ButtonRelease-1>", self.on_release)
        self.slider.configure(command=self.on_drag)

        ctk.CTkFrame(self.frame, height=2, fg_color=Theme.BG_CARD).pack(fill="x", pady=20)
        ctk.CTkButton(self.frame, text="🗑️ 清空比較區", command=self.clear, fg_color="#ef233c", hover_color="#d90429",
                      font=(Theme.FONT, 13)).pack(pady=10, fill="x")

    def add_current(self):
        if self.app.processed_image is None: return
        name = simpledialog.askstring("命名", "請為這張結果圖取名:")
        if name:
            self.comparison_list.append({'name': name, 'img': self.app.processed_image.copy()})
            messagebox.showinfo("成功", f"已加入「{name}」")

    def clear(self):
        self.comparison_list = []
        self.app.show_image(self.app.processed_image)  # 回到單圖
        messagebox.showinfo("已清空", "比較暫存區已清空")

    def on_drag(self, value):
        self.lbl_size.configure(text=f"{int(value)} px")

    def on_release(self, event):
        self.current_size = int(self.slider.get()); self.refresh()

    def refresh(self):
        if not self.comparison_list: return messagebox.showwarning("提示", "比較清單是空的")

        # 直接操作主程式的顯示區來顯示 Gallery
        border = self.app.border_frame
        for w in border.winfo_children(): w.destroy()

        scroll = ctk.CTkScrollableFrame(border, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=5, pady=5)

        cols = 3 if self.current_size < 250 else (2 if self.current_size < 450 else 1)
        for i in range(cols): scroll.grid_columnconfigure(i, weight=1)

        self.gallery_refs = []
        for i, item in enumerate(self.comparison_list):
            # 簡化的縮圖邏輯
            cv_img = item['img']
            if len(cv_img.shape) == 2:
                img_rgb = cv2.cvtColor(cv_img, cv2.COLOR_GRAY2RGB)
            else:
                img_rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)

            pil = Image.fromarray(img_rgb).resize((self.current_size, self.current_size), Image.Resampling.LANCZOS)
            ctk_img = ctk.CTkImage(light_image=pil, dark_image=pil, size=(self.current_size, self.current_size))
            self.gallery_refs.append(ctk_img)

            card = ctk.CTkFrame(scroll, fg_color=Theme.BG_CARD)
            card.grid(row=i // cols, column=i % cols, padx=10, pady=10)
            ctk.CTkLabel(card, text="", image=ctk_img).pack(padx=10, pady=10)
            ctk.CTkLabel(card, text=f"[{i + 1}] {item['name']}", text_color=Theme.TEXT_WHITE,
                         font=(Theme.FONT, 12, "bold")).pack(pady=(0, 10))