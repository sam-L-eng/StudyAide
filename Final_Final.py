import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
from tkinterdnd2 import TkinterDnD
from InputFileParser import fileParser
from QuestionPDFGenerator import QuestionPDFGenerator
import threading
import os
import shutil
import subprocess
import platform


class PDFParserWithProgress:
    def __init__(self, root):
        self.root = root
        self.root.title("StudyAide")
        self.root.geometry("800x600")
        self.root.configure(bg='black')
        
        # Store generated files
        self.generated_files = []
        
        # Create container for switching between pages
        self.container = tk.Frame(root, bg='black')
        self.container.pack(fill=tk.BOTH, expand=True)
        
        # Show upload page first
        self.show_upload_page()
        
    def show_upload_page(self):
        """Display the original drag-and-drop upload interface"""
        # Clear container
        for widget in self.container.winfo_children():
            widget.destroy()
            
        # Reset generated files
        self.generated_files = []
        
        # Create a frame inside container for the upload UI
        upload_frame = tk.Frame(self.container, bg='black')
        upload_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create the original UI components manually but with our callback
        self.create_upload_ui(upload_frame)
        
    def create_upload_ui(self, parent):
        """Recreate the upload UI from UIfile1 with our callback"""
        # Create main frame with border
        main_frame = tk.Frame(parent, bg='black', highlightbackground='white', 
                                   highlightthickness=2)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create drop zone frame
        drop_zone = tk.Frame(main_frame, bg='black', 
                                 highlightbackground='white', highlightthickness=2)
        drop_zone.pack(expand=True, padx=100, pady=100)
        
        # Create canvas for document icon
        canvas = tk.Canvas(drop_zone, width=140, height=180, 
                               bg='black', highlightthickness=0)
        canvas.pack(pady=20)
        
        # Draw document icon
        self.draw_document_icon(canvas)
        
        # Create label
        label = tk.Label(drop_zone, 
                            text="IMPORT / DRAG AND DROP DESIRED FILES HERE",
                            fg='white', bg='black', 
                            font=('Arial', 12, 'bold'))
        label.pack(pady=10)
        
        # Create browse button
        browse_btn = tk.Button(drop_zone, text="Browse Files", 
                                    command=self.browse_file,
                                    bg='#333333', fg='white', 
                                    font=('Arial', 10),
                                    relief=tk.FLAT, padx=20, pady=10,
                                    cursor='hand2')
        browse_btn.pack(pady=10)
        
        # Enable drag and drop
        drop_zone.drop_target_register(1)
        drop_zone.dnd_bind('<<Drop>>', self.drop_file)
        
        # Store references
        self.drop_zone = drop_zone
        
        # Hover effect
        drop_zone.bind('<Enter>', lambda e: drop_zone.configure(highlightbackground='#4444ff'))
        drop_zone.bind('<Leave>', lambda e: drop_zone.configure(highlightbackground='white'))
    
    def draw_document_icon(self, canvas):
        """Draw the document icon"""
        # Main document rectangle
        canvas.create_rectangle(40, 30, 120, 150, outline='white', width=2)
        
        # Folded corner
        canvas.create_line(90, 30, 120, 30, fill='white', width=2)
        canvas.create_line(120, 30, 120, 60, fill='white', width=2)
        canvas.create_line(90, 30, 120, 60, fill='white', width=2)
        
        # Document lines
        canvas.create_rectangle(55, 90, 105, 95, fill='white', outline='white')
        canvas.create_rectangle(55, 105, 105, 110, fill='white', outline='white')
    
    def browse_file(self):
        """Handle browse button click"""
        from tkinter import filedialog
        filename = filedialog.askopenfilename(
            title="Select a PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            self.show_progress_page(filename)
    
    def drop_file(self, event):
        """Handle file drop"""
        files = self.root.tk.splitlist(event.data)
        if files:
            filename = files[0]
            filename = filename.strip('{}')
            if filename.lower().endswith('.pdf'):
                self.show_progress_page(filename)
            else:
                messagebox.showerror("Error", "Please select a PDF file")
        
    def show_progress_page(self, filename):
        """Display progress page while processing"""
        # Clear container
        for widget in self.container.winfo_children():
            widget.destroy()
            
        # Create progress frame
        progress_frame = tk.Frame(self.container, bg='black', highlightbackground='white',
                                 highlightthickness=2)
        progress_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Center content frame
        content_frame = tk.Frame(progress_frame, bg='black')
        content_frame.pack(expand=True)
        
        # Title label
        title_label = tk.Label(content_frame, 
                              text="Processing Document",
                              fg='white', bg='black',
                              font=('Arial', 18, 'bold'))
        title_label.pack(pady=20)
        
        # File name label
        file_label = tk.Label(content_frame,
                             text=f"File: {os.path.basename(filename)}",
                             fg='#cccccc', bg='black',
                             font=('Arial', 10))
        file_label.pack(pady=10)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(content_frame, 
                                           length=400, 
                                           mode='indeterminate',
                                           style='Custom.Horizontal.TProgressbar')
        self.progress_bar.pack(pady=20)
        
        # Status label
        self.status_label = tk.Label(content_frame,
                                    text="Parsing PDF...",
                                    fg='white', bg='black',
                                    font=('Arial', 12))
        self.status_label.pack(pady=10)
        
        # Style for progress bar
        style = ttk.Style()
        style.theme_use('default')
        style.configure('Custom.Horizontal.TProgressbar',
                       background='#4444ff',
                       troughcolor='#333333',
                       bordercolor='white',
                       lightcolor='#4444ff',
                       darkcolor='#4444ff')
        
        # Start progress bar animation
        self.progress_bar.start(10)
        
        # Start processing in a separate thread
        threading.Thread(target=self.process_file_threaded, args=(filename,), daemon=True).start()
    
    def process_file_threaded(self, filename):
        """Process file in separate thread to keep UI responsive"""
        try:
            # Update status
            self.root.after(0, self.update_status, "Reading PDF pages...")
            
            # Parse the PDF using the imported fileParser class
            parser = fileParser(filename)
            
            # Update status
            self.root.after(0, self.update_status, "Extracting questions...")
            
            # Generate PDFs with questions
            generator = QuestionPDFGenerator(parser)
            
            # Update status
            self.root.after(0, self.update_status, "Generating question PDFs...")
            
            # Generate 10 PDFs with 5 questions each
            generated_files = generator.generate_random_pdfs(num_pdfs=10, questions_per_pdf=5)
            
            # Store the generated files
            self.generated_files = generated_files
            
            # Show download page
            self.root.after(500, self.show_download_page, parser, filename)
            
        except Exception as e:
            self.root.after(0, self.show_error, str(e))
    
    def update_status(self, message):
        """Update status label text"""
        if hasattr(self, 'status_label'):
            self.status_label.config(text=message)
    
    def show_download_page(self, parser, filename):
        """Show page with download buttons for generated PDFs"""
        # Stop progress bar
        if hasattr(self, 'progress_bar'):
            self.progress_bar.stop()
        
        # Clear container
        for widget in self.container.winfo_children():
            widget.destroy()
        
        # Create main frame
        main_frame = tk.Frame(self.container, bg='black', highlightbackground='white',
                            highlightthickness=2)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create a center container
        center_container = tk.Frame(main_frame, bg='black')
        center_container.place(relx=0.5, rely=0.5, anchor='center')
        
        # Header section
        header_frame = tk.Frame(center_container, bg='black')
        header_frame.pack(pady=20)
        
        title_label = tk.Label(header_frame,
                            text="Generated Question Sets",
                            fg='white', bg='black',
                            font=('Arial', 20, 'bold'))
        title_label.pack()
        
        subtitle_label = tk.Label(header_frame,
                                text=f"10 PDFs with 5 random questions each",
                                fg='#cccccc', bg='black',
                                font=('Arial', 11))
        subtitle_label.pack(pady=5)
        
        # Summary info
        info_frame = tk.Frame(center_container, bg='#1a1a1a', highlightbackground='white',
                            highlightthickness=1)
        info_frame.pack(pady=10)
        
        info_text = f"Source: {os.path.basename(filename)} | Total Questions Found: {len(parser.qNumber)}"
        info_label = tk.Label(info_frame, text=info_text, fg='white', bg='#1a1a1a',
                            font=('Arial', 10), padx=20, pady=10)
        info_label.pack()
        
        # Download buttons section
        buttons_frame = tk.Frame(center_container, bg='black')
        buttons_frame.pack(pady=10)
        
        # Create grid of download buttons (2 columns, 5 rows)
        for i, pdf_file in enumerate(self.generated_files):
            row = i // 2
            col = i % 2
            
            # Button container
            btn_container = tk.Frame(buttons_frame, bg='#1a1a1a', 
                                    highlightbackground='white', highlightthickness=1)
            btn_container.grid(row=row, column=col, padx=10, pady=10, sticky='ew')
            
            # PDF info
            pdf_name = os.path.basename(pdf_file)
            
            name_label = tk.Label(btn_container, text=pdf_name, fg='white', bg='#1a1a1a',
                                font=('Arial', 11, 'bold'))
            name_label.pack(pady=(10, 5))
            
            # Download button
            download_btn = tk.Button(btn_container, text="Open PDF",
                                    command=lambda f=pdf_file: self.open_pdf(f),
                                    bg='#4444ff', fg='white',
                                    font=('Arial', 10, 'bold'),
                                    relief=tk.FLAT, padx=20, pady=8,
                                    cursor='hand2')
            download_btn.pack(pady=(5, 10))
        
        # Configure grid columns to have minimum width
        buttons_frame.columnconfigure(0, minsize=250)
        buttons_frame.columnconfigure(1, minsize=250)
        
        # Bottom buttons
        bottom_frame = tk.Frame(center_container, bg='black')
        bottom_frame.pack(pady=20)
        
        # Open folder button
        folder_btn = tk.Button(bottom_frame, text="Open Generated Files Folder",
                            command=self.open_folder,
                            bg='#333333', fg='white',
                            font=('Arial', 10, 'bold'),
                            relief=tk.FLAT, padx=20, pady=10,
                            cursor='hand2')
        folder_btn.pack(side=tk.LEFT, padx=5)
        
        # Generate new button
        new_btn = tk.Button(bottom_frame, text="Generate New Set",
                        command=lambda: self.show_upload_page(),
                        bg='#4444ff', fg='white',
                        font=('Arial', 10, 'bold'),
                        relief=tk.FLAT, padx=20, pady=10,
                        cursor='hand2')
        new_btn.pack(side=tk.RIGHT, padx=5)
        
    def open_pdf(self, filepath):
        """Open a PDF file with the default system viewer"""
        try:
            if platform.system() == 'Darwin':  # macOS
                subprocess.call(('open', filepath))
            elif platform.system() == 'Windows':  # Windows
                os.startfile(filepath)
            else:  # linux variants
                subprocess.call(('xdg-open', filepath))
        except Exception as e:
            messagebox.showerror("Error", f"Could not open PDF:\n{str(e)}")
    
    def open_folder(self):
        """Open the folder containing generated PDFs"""
        try:
            folder_path = "generated_pdfs"
            if platform.system() == 'Darwin':  # macOS
                subprocess.call(('open', folder_path))
            elif platform.system() == 'Windows':  # Windows
                os.startfile(folder_path)
            else:  # linux variants
                subprocess.call(('xdg-open', folder_path))
        except Exception as e:
            messagebox.showerror("Error", f"Could not open folder:\n{str(e)}")
    
    def show_error(self, error_message):
        """Show error and return to upload page"""
        if hasattr(self, 'progress_bar'):
            self.progress_bar.stop()
        
        messagebox.showerror("Error", f"Failed to process PDF:\n{error_message}")
        self.show_upload_page()


if __name__ == "__main__":
    root = TkinterDnD.Tk()
    app = PDFParserWithProgress(root)
    root.mainloop()