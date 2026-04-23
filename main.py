import customtkinter as ctk
from tkinter import filedialog, messagebox,
from PIL import Image, ImageTk
import cv2
import numpy as np
from theme import Theme


from plugins.basic import BasicTab
from plugins.median import MedianTab
from plugins.dct import DctTab
from plugins.compare import CompareTab
from plugins.sharpen import SharpenTab
from plugins.draw import DrawTab

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class ImageProcessingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Modular Image Processor")
        self.geometry("1200x800")
        self.configure(fg_color=Theme.BG_MAIN)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 核心變數
        self.raw_file_image = None
        self.original_image = None
        self.processed_image = None

        # [修正] 這裡改成儲存 canvas 的圖片參照，而不是 display_image_ref
        self.tk_image_ref = None
        self.img_scale = 1.0

        # --- 介面建置 ---
        self.setup_sidebar()
        self.setup_main_area()

    def setup_sidebar(self):
        # 側邊欄 (使用 pack 避免排版錯誤)
        self.sidebar = ctk.CTkFrame(self, width=300, corner_radius=0, fg_color=Theme.BG_SIDEBAR)
        self.sidebar.grid(row=0, column=0, rowspan=4, sticky="nsew")

        ctk.CTkLabel(self.sidebar, text="IMAGINE LAB", font=(Theme.FONT, 28, "bold"), text_color=Theme.TEXT_WHITE).pack(
            pady=(40, 20))

        # 載入
        self.btn_load = ctk.CTkButton(self.sidebar, text="📂 載入圖片", command=self.load_image,
                                      fg_color=Theme.BTN_PRIMARY, hover_color=Theme.BTN_PRIMARY_HOVER,
                                      font=(Theme.FONT, 14), height=40)
        self.btn_load.pack(padx=20, pady=10, fill="x")

        # 存檔
        self.btn_save = ctk.CTkButton(self.sidebar, text="💾 儲存結果", command=self.save_image, state="disabled",
                                      fg_color="transparent", border_width=2, border_color=Theme.BTN_SAVE,
                                      text_color=Theme.BTN_SAVE, font=(Theme.FONT, 14), height=40)
        self.btn_save.pack(padx=20, pady=(0, 20), fill="x")

        ctk.CTkFrame(self.sidebar, height=2, fg_color=Theme.BG_CARD).pack(fill="x", padx=20, pady=5)

        # 疊加區
        ctk.CTkLabel(self.sidebar, text="進階流程", text_color=Theme.TEXT_GRAY, font=(Theme.FONT, 12)).pack(
            pady=(10, 5))

        self.btn_confirm = ctk.CTkButton(self.sidebar, text="⬇️ 確認疊加效果", command=self.confirm_stack,
                                         state="disabled", fg_color="#fb8500", hover_color="#ffb703",
                                         font=(Theme.FONT, 14, "bold"), text_color="#222222", height=40)
        self.btn_confirm.pack(padx=20, pady=5, fill="x")

        self.btn_reset = ctk.CTkButton(self.sidebar, text="↺ 重置回原檔", command=self.reset_original,
                                       state="disabled", fg_color="#444444", hover_color="#666666",
                                       font=(Theme.FONT, 14), height=40)
        self.btn_reset.pack(padx=20, pady=5, fill="x")

        self.btn_add_compare = ctk.CTkButton(self.sidebar, text="➕ 加入比較清單", command=self.add_to_compare,
                                             state="disabled", fg_color=Theme.BTN_DANGER,
                                             hover_color=Theme.BTN_DANGER_HOVER, font=(Theme.FONT, 14), height=40)
        self.btn_add_compare.pack(padx=20, pady=(20, 10), fill="x")

        # 分頁
        self.tabview = ctk.CTkTabview(self.sidebar, width=250, fg_color="transparent",
                                      segmented_button_fg_color=Theme.BG_CARD,
                                      segmented_button_selected_color=Theme.BTN_ACTION)
        self.tabview.pack(padx=10, pady=10, fill="both", expand=True)

        # 初始化插件
        self.plugin_basic = BasicTab(self, self.tabview.add("基本"))
        self.plugin_sharpen = SharpenTab(self, self.tabview.add("銳利化"))
        self.plugin_draw = DrawTab(self, self.tabview.add("畫筆"))  # 畫筆插件
        self.plugin_median = MedianTab(self, self.tabview.add("濾波"))
        self.plugin_dct = DctTab(self, self.tabview.add("DCT"))
        self.plugin_compare = CompareTab(self, self.tabview.add("比較"))

    def setup_main_area(self):
        self.image_frame = ctk.CTkFrame(self, corner_radius=15, fg_color=Theme.BG_MAIN)
        self.image_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.border_frame = ctk.CTkFrame(self.image_frame, corner_radius=15, fg_color="#202020", border_width=2,
                                         border_color="#333333")
        self.border_frame.pack(fill="both", expand=True)

        # [修正重點] 使用 Canvas 替代 Label，解決座標誤差與屬性錯誤
        self.canvas = ctk.CTkCanvas(self.border_frame, bg="#202020", highlightthickness=0, bd=0)
        self.canvas.place(relx=0.5, rely=0.5, anchor="center")

        # 綁定事件轉發
        self.canvas.bind("<Button-1>", self.forward_mouse_down)
        self.canvas.bind("<B1-Motion>", self.forward_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.forward_mouse_up)

        # 初始提示文字 (畫在 Canvas 上)
        self.lbl_placeholder = ctk.CTkLabel(self.border_frame, text="請載入圖片", font=(Theme.FONT, 20),
                                            text_color=Theme.TEXT_GRAY)
        self.lbl_placeholder.place(relx=0.5, rely=0.5, anchor="center")
    # --- 滑鼠事件轉發 ---
    def forward_mouse_down(self, event):
        if self.tabview.get() == "畫筆": self.plugin_draw.on_mouse_down(event)

    def forward_mouse_drag(self, event):
        if self.tabview.get() == "畫筆": self.plugin_draw.on_mouse_drag(event)

    def forward_mouse_up(self, event):
        if self.tabview.get() == "畫筆": self.plugin_draw.on_mouse_up(event)

    def show_image(self, cv_img):
        """ 顯示圖片 (Canvas 版) """
        if hasattr(self, 'lbl_placeholder'):
            self.lbl_placeholder.place_forget()
        # [修正] 移除舊的 w.destroy 邏輯，直接清空 Canvas
        self.canvas.delete("all")

        if len(cv_img.shape) == 2:
            img_rgb = cv2.cvtColor(cv_img, cv2.COLOR_GRAY2RGB)
        else:
            img_rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)

        h, w, _ = img_rgb.shape
        # 確保有寬高可計算
        display_w = self.border_frame.winfo_width() if self.border_frame.winfo_width() > 1 else 800
        display_h = self.border_frame.winfo_height() if self.border_frame.winfo_height() > 1 else 600

        self.img_scale = min(display_w / w, display_h / h)

        new_w = int(w * self.img_scale)
        new_h = int(h * self.img_scale)

        # 縮放
        pil_image = Image.fromarray(img_rgb).resize((new_w, new_h), Image.Resampling.LANCZOS)

        # [修正] 轉為 Canvas 專用的 PhotoImage
        self.tk_image_ref = ImageTk.PhotoImage(pil_image)

        # 設定 Canvas 大小並繪圖
        self.canvas.configure(width=new_w, height=new_h)
        self.canvas.create_image(0, 0, image=self.tk_image_ref, anchor="nw")

    # --- 核心邏輯 ---
    def load_image(self):
        path = filedialog.askopenfilename()
        if not path: return
        try:
            self.raw_file_image = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
            self.original_image = self.raw_file_image.copy()
            self.processed_image = self.original_image.copy()
            self.show_image(self.original_image)

            self.btn_save.configure(state="normal", fg_color=Theme.BTN_SAVE, text_color="white")
            self.btn_add_compare.configure(state="normal")
            self.btn_confirm.configure(state="normal")
            self.btn_reset.configure(state="normal")
        except Exception as e:
            messagebox.showerror("Err", str(e))

    def confirm_stack(self):
        if self.processed_image is None: return
        self.original_image = self.processed_image.copy()
        messagebox.showinfo("成功", "效果已疊加！\n現在的操作將基於這張新圖。")

    def reset_original(self):
        if self.raw_file_image is None: return
        self.original_image = self.raw_file_image.copy()
        self.processed_image = self.original_image.copy()
        self.show_image(self.processed_image)
        messagebox.showinfo("重置", "已還原至原始檔案。")

    def save_image(self):
        if self.processed_image is None: return
        path = filedialog.asksaveasfilename(defaultextension=".png")
        if path: cv2.imencode(".png", self.processed_image)[1].tofile(path)

    def add_to_compare(self):
        self.plugin_compare.add_current()


if __name__ == "__main__":
    app = ImageProcessingApp()
    app.mainloop()