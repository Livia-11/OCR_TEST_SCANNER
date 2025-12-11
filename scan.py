# OCR Text Scanner - No NumPy/OpenCV Required
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from PIL import Image, ImageTk, ImageDraw
import pytesseract
import os

# ============ CONFIGURE TESSERACT PATH ============
# Update this path to match your Tesseract installation
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# ==================================================

class OCRScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("OCR Text Scanner v1.0")
        self.root.geometry("1200x700")
        
        # Check Tesseract installation
        self.check_tesseract()
        
        # Variables
        self.image = None
        self.original_image = None
        self.tk_image = None
        self.roi_coords = None
        self.drawing = False
        self.rect_start = None
        
        # Create GUI
        self.create_widgets()
        
        # Print success message
        print("=" * 50)
        print("OCR Scanner Started Successfully!")
        print("=" * 50)
    
    def check_tesseract(self):
        """Verify Tesseract is accessible"""
        try:
            version = pytesseract.get_tesseract_version()
            print(f"✅ Tesseract version: {version}")
        except Exception as e:
            error_msg = (
                "TESSERACT NOT FOUND!\n\n"
                "Please ensure:\n"
                "1. Tesseract OCR is installed\n"
                "2. Update line 11 in the code with correct path\n\n"
                "Common paths:\n"
                "• C:\\Program Files\\Tesseract-OCR\\tesseract.exe\n"
                "• C:\\Program Files (x86)\\Tesseract-OCR\\tesseract.exe\n\n"
                "Error details: " + str(e)
            )
            messagebox.showerror("Configuration Error", error_msg)
            self.root.after(100, self.root.destroy)  # Close app
    
    def create_widgets(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Image display
        left_frame = ttk.LabelFrame(main_frame, text="Image Preview", padding="5")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Canvas with scrollbars
        canvas_container = ttk.Frame(left_frame)
        canvas_container.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(canvas_container, bg='#f0f0f0', highlightthickness=1, highlightbackground='#ccc')
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(canvas_container, orient=tk.VERTICAL, command=self.canvas.yview)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.configure(yscrollcommand=v_scroll.set)
        
        h_scroll = ttk.Scrollbar(left_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        self.canvas.configure(xscrollcommand=h_scroll.set)
        
        # Bind mouse events for ROI
        self.canvas.bind("<ButtonPress-1>", self.start_roi)
        self.canvas.bind("<B1-Motion>", self.draw_roi)
        self.canvas.bind("<ButtonRelease-1>", self.end_roi)
        
        # Right panel - Controls and Text
        right_frame = ttk.Frame(main_frame, width=450)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=False)
        
        # Control buttons
        control_frame = ttk.LabelFrame(right_frame, text="Controls", padding="10")
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Create buttons
        button_data = [
            ("📁 Load Image", self.load_image, "#4CAF50"),
            ("🔍 Run OCR", self.run_ocr, "#2196F3"),
            ("🗑️ Clear ROI", self.clear_roi, "#FF9800"),
            ("📋 Copy Text", self.copy_to_clipboard, "#9C27B0"),
            ("🗑️ Clear All", self.clear_all, "#f44336"),
        ]
        
        for text, command, color in button_data:
            btn = tk.Button(
                control_frame, 
                text=text, 
                command=command,
                bg=color,
                fg='white',
                font=('Arial', 10, 'bold'),
                relief=tk.RAISED,
                padx=10,
                pady=5
            )
            btn.pack(fill=tk.X, pady=3)
        
        # Status area
        status_frame = ttk.Frame(control_frame)
        status_frame.pack(fill=tk.X, pady=10)
        
        self.status_label = tk.Label(
            status_frame, 
            text="✅ Ready to scan!", 
            bg='#e8f5e9',
            fg='#2e7d32',
            font=('Arial', 9, 'bold'),
            padx=10,
            pady=5,
            relief=tk.SUNKEN
        )
        self.status_label.pack(fill=tk.X)
        
        self.roi_label = tk.Label(
            status_frame,
            text="ROI: Not selected",
            bg='#e3f2fd',
            fg='#1565c0',
            font=('Arial', 9),
            padx=10,
            pady=2
        )
        self.roi_label.pack(fill=tk.X, pady=(5, 0))
        
        # Text display area
        text_frame = ttk.LabelFrame(right_frame, text="Extracted Text", padding="10")
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        # Statistics bar
        stats_frame = tk.Frame(text_frame, bg='#e8eaf6')
        stats_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.stats_label = tk.Label(
            stats_frame,
            text="Characters: 0 | Words: 0 | Lines: 0",
            bg='#e8eaf6',
            fg='#3f51b5',
            font=('Arial', 9)
        )
        self.stats_label.pack(pady=3)
        
        # Text display with scrollbar
        self.text_display = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            font=('Consolas', 10),
            bg='white',
            height=20,
            width=50,
            padx=10,
            pady=10
        )
        self.text_display.pack(fill=tk.BOTH, expand=True)
    
    def load_image(self):
        """Load an image file"""
        file_path = filedialog.askopenfilename(
            title="Select Image File",
            filetypes=[
                ("All images", "*.png *.jpg *.jpeg *.bmp *.tiff *.gif"),
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                # Open image
                self.original_image = Image.open(file_path)
                self.image = self.original_image.copy()
                self.roi_coords = None
                
                # Display image
                self.display_image()
                
                # Update status
                filename = os.path.basename(file_path)
                width, height = self.original_image.size
                self.status_label.config(
                    text=f"✅ Loaded: {filename} ({width}x{height})",
                    bg='#e8f5e9',
                    fg='#2e7d32'
                )
                self.roi_label.config(text="ROI: Not selected")
                
                # Clear previous text
                self.text_display.delete(1.0, tk.END)
                self.update_stats()
                
                print(f"Image loaded: {filename}")
                
            except Exception as e:
                messagebox.showerror("Load Error", f"Cannot load image:\n{str(e)}")
    
    def display_image(self):
        """Display image on canvas"""
        if self.image:
            # Clear canvas
            self.canvas.delete("all")
            
            # Convert to PhotoImage
            self.tk_image = ImageTk.PhotoImage(self.image)
            
            # Display on canvas
            self.image_id = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_image)
            
            # Update scroll region
            bbox = self.canvas.bbox(self.image_id)
            if bbox:
                self.canvas.config(scrollregion=bbox)
            
            # Keep reference
            self.canvas.image_ref = self.tk_image
    
    def start_roi(self, event):
        """Start drawing ROI rectangle"""
        if self.image:
            self.drawing = True
            self.rect_start = (event.x, event.y)
            
            # Create temporary rectangle
            self.temp_rect = self.canvas.create_rectangle(
                event.x, event.y, event.x, event.y,
                outline='red', width=2, dash=(5, 2),
                tags="temp_roi"
            )
    
    def draw_roi(self, event):
        """Update ROI rectangle while dragging"""
        if self.drawing and self.temp_rect:
            self.canvas.coords(
                self.temp_rect,
                self.rect_start[0], self.rect_start[1],
                event.x, event.y
            )
    
    def end_roi(self, event):
        """Finish drawing ROI"""
        if self.drawing:
            self.drawing = False
            
            # Get final coordinates
            x1, y1 = self.rect_start
            x2, y2 = event.x, event.y
            
            # Adjust for canvas scroll offset
            canvas_x = self.canvas.canvasx(0)
            canvas_y = self.canvas.canvasy(0)
            
            img_x1 = max(0, x1 - canvas_x)
            img_y1 = max(0, y1 - canvas_y)
            img_x2 = max(0, x2 - canvas_x)
            img_y2 = max(0, y2 - canvas_y)
            
            # Ensure x1 < x2 and y1 < y2
            if img_x1 > img_x2:
                img_x1, img_x2 = img_x2, img_x1
            if img_y1 > img_y2:
                img_y1, img_y2 = img_y2, img_y1
            
            # Remove temporary rectangle
            self.canvas.delete("temp_roi")
            
            # Check if ROI is large enough
            if (img_x2 - img_x1) > 20 and (img_y2 - img_y1) > 20:
                self.roi_coords = (img_x1, img_y1, img_x2, img_y2)
                self.draw_permanent_roi()
                
                width = img_x2 - img_x1
                height = img_y2 - img_y1
                self.roi_label.config(
                    text=f"ROI: {img_x1},{img_y1} to {img_x2},{img_y2} ({width}x{height})",
                    bg='#e3f2fd',
                    fg='#1565c0'
                )
                print(f"ROI set: {img_x1},{img_y1} to {img_x2},{img_y2}")
            else:
                self.roi_label.config(
                    text="ROI: Selection too small - try again",
                    bg='#ffebee',
                    fg='#c62828'
                )
    
    def draw_permanent_roi(self):
        """Draw permanent ROI on image"""
        if self.roi_coords and self.original_image:
            # Create copy with ROI rectangle
            img_copy = self.original_image.copy()
            draw = ImageDraw.Draw(img_copy)
            x1, y1, x2, y2 = self.roi_coords
            draw.rectangle([x1, y1, x2, y2], outline='red', width=3)
            
            self.image = img_copy
            self.display_image()
    
    def clear_roi(self):
        """Clear ROI selection"""
        self.roi_coords = None
        if self.original_image:
            self.image = self.original_image.copy()
            self.display_image()
        self.roi_label.config(
            text="ROI: Not selected",
            bg='#e3f2fd',
            fg='#1565c0'
        )
        print("ROI cleared")
    
    def clear_all(self):
        """Clear everything"""
        self.image = None
        self.original_image = None
        self.tk_image = None
        self.roi_coords = None
        self.canvas.delete("all")
        self.text_display.delete(1.0, tk.END)
        self.status_label.config(
            text="✅ Ready to scan!",
            bg='#e8f5e9',
            fg='#2e7d32'
        )
        self.roi_label.config(
            text="ROI: Not selected",
            bg='#e3f2fd',
            fg='#1565c0'
        )
        self.update_stats()
        print("All cleared")
    
    def run_ocr(self):
        """Perform OCR on image"""
        if not self.original_image:
            messagebox.showwarning("No Image", "Please load an image first!")
            return
        
        self.status_label.config(
            text="⏳ Processing OCR...",
            bg='#fff3e0',
            fg="#3acfaa"
        )
        self.root.update()  # Update UI immediately
        
        try:
            # Get image region for OCR
            if self.roi_coords:
                x1, y1, x2, y2 = self.roi_coords
                ocr_image = self.original_image.crop((x1, y1, x2, y2))
                roi_info = f" (ROI: {x2-x1}x{y2-y1})"
            else:
                ocr_image = self.original_image
                roi_info = ""
            
            print(f"Running OCR{roi_info}...")
            
            # Perform OCR
            text = pytesseract.image_to_string(ocr_image)
            
            # Display extracted text
            self.text_display.delete(1.0, tk.END)
            self.text_display.insert(1.0, text)
            
            # Update statistics
            self.update_stats()
            
            # Create visual overlay
            self.create_text_overlay(ocr_image)
            
            self.status_label.config(
                text=f"✅ OCR Complete{roi_info}",
                bg='#e8f5e9',
                fg='#2e7d32'
            )
            
            print(f"OCR complete{roi_info}")
            
        except Exception as e:
            self.status_label.config(
                text="❌ OCR Failed",
                bg='#ffebee',
                fg='#c62828'
            )
            messagebox.showerror("OCR Error", 
                f"OCR processing failed:\n\n{str(e)}\n\n"
                "Possible solutions:\n"
                "1. Check Tesseract installation\n"
                "2. Try a clearer image\n"
                "3. Ensure image contains text")
            print(f"OCR error: {e}")
    
    def create_text_overlay(self, image):
        """Create overlay showing detected text regions"""
        if not self.original_image:
            return
        
        try:
            # Get detailed OCR data
            ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Create overlay image
            if self.roi_coords:
                overlay = self.original_image.copy()
                offset_x, offset_y = self.roi_coords[0], self.roi_coords[1]
            else:
                overlay = self.original_image.copy()
                offset_x, offset_y = 0, 0
            
            draw = ImageDraw.Draw(overlay)
            
            # Draw bounding boxes for high-confidence detections
            n_boxes = len(ocr_data['level'])
            boxes_drawn = 0
            
            for i in range(n_boxes):
                confidence = int(ocr_data['conf'][i])
                if confidence > 60:  # Only high confidence
                    x = ocr_data['left'][i] + offset_x
                    y = ocr_data['top'][i] + offset_y
                    w = ocr_data['width'][i]
                    h = ocr_data['height'][i]
                    
                    # Draw green rectangle
                    draw.rectangle([x, y, x + w, y + h], outline='#4CAF50', width=1)
                    boxes_drawn += 1
            
            self.image = overlay
            self.display_image()
            
            if boxes_drawn > 0:
                print(f"Overlay: {boxes_drawn} text regions highlighted")
            
        except Exception as e:
            print(f"Note: Could not create overlay ({e})")
    
    def update_stats(self):
        """Update text statistics"""
        text = self.text_display.get(1.0, tk.END)
        char_count = len(text.replace('\n', '').replace(' ', ''))
        word_count = len(text.split())
        line_count = text.count('\n')
        
        self.stats_label.config(
            text=f"Characters: {char_count:,} | Words: {word_count:,} | Lines: {line_count:,}"
        )
    
    def copy_to_clipboard(self):
        """Copy extracted text to clipboard"""
        text = self.text_display.get(1.0, tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            
            # Show temporary confirmation
            self.status_label.config(
                text="✅ Text copied to clipboard!",
                bg='#e8f5e9',
                fg='#2e7d32'
            )
            
            # Reset after 2 seconds
            self.root.after(2000, lambda: self.status_label.config(
                text="✅ Ready",
                bg='#e8f5e9',
                fg='#2e7d32'
            ))
            
            print("Text copied to clipboard")

def main():
    # Create main window
    root = tk.Tk()
    
    # Window configuration
    root.title("OCR Text Scanner")
    root.geometry("1200x700")
    
    # Center window
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    # Create application
    app = OCRScannerApp(root)
    
    # Start main loop
    root.mainloop()

if __name__ == "__main__":
    main()