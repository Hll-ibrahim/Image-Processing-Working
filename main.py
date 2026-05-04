import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from PIL import Image, ImageTk
import numpy as np

class ImageProcessingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Dijital Görüntü İşleme - Ödev 1")
        self.root.geometry("1000x600")

        self.original_image = None
        self.processed_image = None
        self.tk_original = None
        self.tk_processed = None

        self.setup_gui()

    def setup_gui(self):
        # Üst Menü Çubuğu
        menubar = tk.Menu(self.root)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Görüntü Aç (Open File)", command=self.open_file)
        file_menu.add_command(label="Farklı Kaydet (Save As)", command=self.save_file)
        file_menu.add_separator()
        menubar.add_cascade(label="Dosya", menu=file_menu)

        exitbar = tk.Menu(self.root, tearoff=0)
        menubar.add_cascade(label="Çıkış", command=self.root.quit)
        
        self.root.config(menu=menubar)

        # Yan Panel (Side Bar)
        sidebar = tk.Frame(self.root, width=200, bg="lightgray", relief=tk.SUNKEN, borderwidth=2)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)

        btn_gray = tk.Button(sidebar, text="Gri Seviye (RGB -> Gray)", command=self.convert_to_grayscale)
        btn_gray.pack(pady=5, padx=10, fill=tk.X)

        btn_yuv = tk.Button(sidebar, text="YUV Renk Uzayı (Ayrı Kanallar)", command=self.convert_to_yuv)
        btn_yuv.pack(pady=5, padx=10, fill=tk.X)

        btn_thresh = tk.Button(sidebar, text="Binary Dönüşüm (Threshold)", command=self.apply_threshold)
        btn_thresh.pack(pady=5, padx=10, fill=tk.X)

        btn_hist = tk.Button(sidebar, text="Histogram Çiz", command=self.show_histogram)
        btn_hist.pack(pady=5, padx=10, fill=tk.X)

        btn_hist_eq = tk.Button(sidebar, text="Histogram Eşitleme (CDF)", command=self.histogram_equalization)
        btn_hist_eq.pack(pady=5, padx=10, fill=tk.X)

        btn_contrast = tk.Button(sidebar, text="Kontrast Germe", command=self.contrast_stretching)
        btn_contrast.pack(pady=5, padx=10, fill=tk.X)

        # Görselleştirme Panelleri (Canvas)
        self.canvas_frame = tk.Frame(self.root)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.canvas_orig = tk.Canvas(self.canvas_frame, bg="white", width=400, height=500)
        self.canvas_orig.pack(side=tk.LEFT, padx=10, pady=10, expand=True)
        self.canvas_orig.create_text(200, 250, text="Orijinal Görüntü", fill="gray")

        self.canvas_proc = tk.Canvas(self.canvas_frame, bg="white", width=400, height=500)
        self.canvas_proc.pack(side=tk.RIGHT, padx=10, pady=10, expand=True)
        self.canvas_proc.create_text(200, 250, text="İşlenmiş Görüntü", fill="gray")

    def open_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp")])
        if filepath:
            img = Image.open(filepath).convert("RGB")
            # Ekrana sığması için yeniden boyutlandırma
            img.thumbnail((400, 500))
            self.original_image = np.array(img)
            self.processed_image = None
            self.display_image(self.original_image, is_original=True)
            self.canvas_proc.delete("all")

    def save_file(self):
        if self.processed_image is None:
            messagebox.showwarning("Uyarı", "Kaydedilecek işlenmiş bir görüntü yok!")
            return
        filepath = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if filepath:
            img = Image.fromarray(self.processed_image.astype('uint8'))
            img.save(filepath)
            messagebox.showinfo("Başarılı", "Görüntü başarıyla kaydedildi.")

    def display_image(self, img_array, is_original=False):
        img = Image.fromarray(img_array.astype('uint8'))
        tk_img = ImageTk.PhotoImage(image=img)
        if is_original:
            self.tk_original = tk_img
            self.canvas_orig.delete("all")
            self.canvas_orig.create_image(200, 250, image=self.tk_original, anchor=tk.CENTER)
        else:
            self.tk_processed = tk_img
            self.canvas_proc.delete("all")
            self.canvas_proc.create_image(200, 250, image=self.tk_processed, anchor=tk.CENTER)

    def check_image_loaded(self):
        if self.original_image is None:
            messagebox.showerror("Hata", "Lütfen önce bir görüntü seçin!")
            return False
        return True

    def get_grayscale_array(self):
        R = self.original_image[:, :, 0]
        G = self.original_image[:, :, 1]
        B = self.original_image[:, :, 2]
        # Y = 0.299R + 0.587G + 0.114B
        gray = 0.299 * R + 0.587 * G + 0.114 * B
        return gray

    def convert_to_grayscale(self):
        if not self.check_image_loaded(): return
        gray = self.get_grayscale_array()
        self.processed_image = gray
        self.display_image(self.processed_image)

    def convert_to_yuv(self):
        if not self.check_image_loaded(): return
        R = self.original_image[:, :, 0]
        G = self.original_image[:, :, 1]
        B = self.original_image[:, :, 2]

        Y = 0.299 * R + 0.587 * G + 0.114 * B
        U = -0.147 * R - 0.289 * G + 0.436 * B
        V = 0.615 * R - 0.515 * G - 0.100 * B

        # Gösterim için U ve V'yi 0-255 aralığına normalize edelim
        U_norm = U + 128
        V_norm = V + 128

        # Yan yana birleştirerek gösterme (Hstack)
        Y_img = Image.fromarray(np.clip(Y, 0, 255).astype('uint8'))
        U_img = Image.fromarray(np.clip(U_norm, 0, 255).astype('uint8'))
        V_img = Image.fromarray(np.clip(V_norm, 0, 255).astype('uint8'))

        Y_img.thumbnail((130, 500))
        U_img.thumbnail((130, 500))
        V_img.thumbnail((130, 500))

        # Yeni bir pencerede kanalları ayrı ayrı göster
        yuv_win = tk.Toplevel(self.root)
        yuv_win.title("YUV Kanalları")
        
        lbl_y = tk.Label(yuv_win, text="Y Kanalı (Luma)")
        lbl_y.grid(row=0, column=0)
        lbl_u = tk.Label(yuv_win, text="U Kanalı (Chroma)")
        lbl_u.grid(row=0, column=1)
        lbl_v = tk.Label(yuv_win, text="V Kanalı (Chroma)")
        lbl_v.grid(row=0, column=2)

        self.tk_y = ImageTk.PhotoImage(Y_img)
        self.tk_u = ImageTk.PhotoImage(U_img)
        self.tk_v = ImageTk.PhotoImage(V_img)

        tk.Label(yuv_win, image=self.tk_y).grid(row=1, column=0, padx=5)
        tk.Label(yuv_win, image=self.tk_u).grid(row=1, column=1, padx=5)
        tk.Label(yuv_win, image=self.tk_v).grid(row=1, column=2, padx=5)

    def apply_threshold(self):
        if not self.check_image_loaded(): return
        threshold_val = simpledialog.askinteger("Input", "Eşik değerini girin (0-255):", minvalue=0, maxvalue=255)
        if threshold_val is not None:
            gray = self.get_grayscale_array()
            binary = np.where(gray >= threshold_val, 255, 0)
            self.processed_image = binary
            self.display_image(self.processed_image)

    def compute_histogram(self, image_array):
        hist = np.zeros(256, dtype=int)
        for pixel in image_array.flatten():
            hist[int(pixel)] += 1
        return hist

    def show_histogram(self):
        if not self.check_image_loaded(): return
        gray = self.get_grayscale_array()
        hist = self.compute_histogram(gray)

        # Tkinter Canvas ile kendi grafik çizimimiz (Kütüphanesiz)
        hist_win = tk.Toplevel(self.root)
        hist_win.title("Gri Seviye Histogramı")
        canvas_w = 512
        canvas_h = 300
        hist_canvas = tk.Canvas(hist_win, width=canvas_w, height=canvas_h, bg='white')
        hist_canvas.pack(padx=10, pady=10)

        max_val = np.max(hist)
        if max_val > 0:
            for i in range(256):
                bar_height = int((hist[i] / max_val) * (canvas_h - 20))
                x = i * 2
                hist_canvas.create_line(x, canvas_h, x, canvas_h - bar_height, fill='black', width=2)

    def histogram_equalization(self):
        if not self.check_image_loaded(): return
        gray = self.get_grayscale_array()
        hist = self.compute_histogram(gray)
        
        # Kümülatif Dağılım Fonksiyonu (CDF)
        cdf = np.zeros(256, dtype=float)
        cdf[0] = hist[0]
        for i in range(1, 256):
            cdf[i] = cdf[i-1] + hist[i]

        cdf_min = np.min(cdf[cdf > 0])
        total_pixels = gray.size

        # CDF Normalize Etme Formülü
        cdf_normalized = ((cdf - cdf_min) / (total_pixels - cdf_min)) * 255
        cdf_normalized = np.round(cdf_normalized).astype('uint8')

        # Yeni pikselleri atama
        equalized_img = np.zeros_like(gray)
        for i in range(gray.shape[0]):
            for j in range(gray.shape[1]):
                equalized_img[i, j] = cdf_normalized[int(gray[i, j])]

        self.processed_image = equalized_img
        self.display_image(self.processed_image)

    def contrast_stretching(self):
        if not self.check_image_loaded(): return
        min_val = simpledialog.askinteger("Input", "Alt sınır değerini girin (0-255):", minvalue=0, maxvalue=255)
        max_val = simpledialog.askinteger("Input", "Üst sınır değerini girin (0-255):", minvalue=0, maxvalue=255)
        
        if min_val is not None and max_val is not None:
            if min_val >= max_val:
                messagebox.showerror("Hata", "Alt sınır üst sınırdan küçük olmalıdır!")
                return
            
            gray = self.get_grayscale_array()
            img_min = np.min(gray)
            img_max = np.max(gray)

            # Dinamik aralığı genişletme (Normalizasyon)
            stretched = ((gray - img_min) / (img_max - img_min)) * (max_val - min_val) + min_val
            stretched = np.clip(stretched, 0, 255)

            self.processed_image = stretched
            self.display_image(self.processed_image)

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageProcessingApp(root)
    root.mainloop()