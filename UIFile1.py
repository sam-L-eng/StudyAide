import tkinter as tk
from tkinter import filedialog, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD
from InputFileParser import fileParser


class PDFParserUI:
    def __init__(self, root, on_file_selected=None):  # ADD THIS PARAMETER
        self.root = root
        self.on_file_selected = on_file_selected  # ADD THIS LINE
        
        self.root.title("PDF Parser")
        self.root.geometry("800x600")
        self.root.configure(bg='black')
        
        # Create main frame with border
        self.main_frame = tk.Frame(root, bg='black', highlightbackground='white', 
                                   highlightthickness=2)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create drop zone frame
        self.drop_zone = tk.Frame(self.main_frame, bg='black', 
                                 highlightbackground='white', highlightthickness=2)
        self.drop_zone.pack(expand=True, padx=100, pady=100)
        
        # Create canvas for document icon
        self.canvas = tk.Canvas(self.drop_zone, width=140, height=180, 
                               bg='black', highlightthickness=0)
        self.canvas.pack(pady=20)
        
        # Draw document icon
        self.draw_document_icon()
        
        # Create label
        self.label = tk.Label(self.drop_zone, 
                            text="IMPORT / DRAG AND DROP DESIRED FILES HERE",
                            fg='white', bg='black', 
                            font=('Arial', 12, 'bold'))
        self.label.pack(pady=10)
        
        # Create browse button
        self.browse_btn = tk.Button(self.drop_zone, text="Browse Files", 
                                    command=self.browse_file,
                                    bg='#333333', fg='white', 
                                    font=('Arial', 10),
                                    relief=tk.FLAT, padx=20, pady=10,
                                    cursor='hand2')
        self.browse_btn.pack(pady=10)
        
        # Enable drag and drop
        self.drop_zone.drop_target_register(DND_FILES)
        self.drop_zone.dnd_bind('<<Drop>>', self.drop_file)
        
        # Hover effect
        self.drop_zone.bind('<Enter>', self.on_enter)
        self.drop_zone.bind('<Leave>', self.on_leave)
        
    def draw_document_icon(self):
        # Main document rectangle
        self.canvas.create_rectangle(40, 30, 120, 150, outline='white', width=2)
        
        # Folded corner
        self.canvas.create_line(90, 30, 120, 30, fill='white', width=2)
        self.canvas.create_line(120, 30, 120, 60, fill='white', width=2)
        self.canvas.create_line(90, 30, 120, 60, fill='white', width=2)
        
        # Document lines
        self.canvas.create_rectangle(55, 90, 105, 95, fill='white', outline='white')
        self.canvas.create_rectangle(55, 105, 105, 110, fill='white', outline='white')
        
    def on_enter(self, event):
        self.drop_zone.configure(highlightbackground='#4444ff')
        
    def on_leave(self, event):
        self.drop_zone.configure(highlightbackground='white')
        
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Select a PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            # MODIFY THIS SECTION
            if self.on_file_selected:
                self.on_file_selected(filename)
            else:
                self.process_file(filename)
            
    def drop_file(self, event):
        files = self.root.tk.splitlist(event.data)
        if files:
            filename = files[0]
            # Remove curly braces if present (Windows drag-drop issue)
            filename = filename.strip('{}')
            if filename.lower().endswith('.pdf'):
                # MODIFY THIS SECTION
                if self.on_file_selected:
                    self.on_file_selected(filename)
                else:
                    self.process_file(filename)
            else:
                messagebox.showerror("Error", "Please select a PDF file")
                
    def process_file(self, filename):
        try:
            # Parse the PDF using the imported fileParser class
            parser = fileParser(filename)
            
            # Show results
            result_msg = f"PDF Parsed Successfully!\n\n"
            result_msg += f"Total words found: {len(parser.Qlist)}\n"
            result_msg += f"Questions found: {len(parser.qNumber)}\n"
            
            if parser.qNumber:
                result_msg += f"Question range: {parser.lowerbound} to {parser.upperbound}\n\n"
                result_msg += f"Question numbers: {parser.qNumber}"
            else:
                result_msg += "No questions detected in the document."
            
            messagebox.showinfo("Parsing Complete", result_msg)
            
            # Optional: Print to console
            print("\n" + "="*50)
            print("PARSING RESULTS")
            print("="*50)
            print(f"File: {filename}")
            print(f"Total words: {len(parser.Qlist)}")
            print(f"Questions: {parser.qNumber}")
            print("="*50 + "\n")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to parse PDF:\n{str(e)}")


if __name__ == "__main__":
    root = TkinterDnD.Tk()
    app = PDFParserUI(root)
    root.mainloop()