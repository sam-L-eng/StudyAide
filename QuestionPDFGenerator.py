from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from InputFileParser import fileParser
import random
import os


class QuestionPDFGenerator:
    """
    Takes parsed PDF data and generates new PDFs with randomized questions.
    Uses the existing fileParser without modification.
    """
    
    def __init__(self, parser):
        """
        Initialize with a fileParser instance that has already parsed a PDF
        
        Args:
            parser: An instance of fileParser that has processed a PDF
        """
        self.parser = parser
        self.questions = self.extract_questions()
        
    def extract_questions(self):
        """
        Extract individual questions from the parsed data.
        Uses question numbers as bookmarks to isolate each question.
        
        Returns:
            Dictionary with question numbers as keys and question text as values
        """
        questions_dict = {}
        
        if not self.parser.qNumber:
            print("No questions found in the document")
            return questions_dict
        
        # Sort question numbers to ensure correct order
        sorted_q_numbers = sorted(self.parser.qNumber)
        
        for i, q_num in enumerate(sorted_q_numbers):
            # Find the index of this question number in Qlist
            try:
                start_idx = self.parser.Qlist.index(q_num)
            except ValueError:
                continue
            
            # Find the end index (either next question or end of list)
            if i < len(sorted_q_numbers) - 1:
                next_q_num = sorted_q_numbers[i + 1]
                try:
                    end_idx = self.parser.Qlist.index(next_q_num)
                except ValueError:
                    end_idx = len(self.parser.Qlist)
            else:
                end_idx = len(self.parser.Qlist)
            
            # Extract the question text (everything between this question and the next)
            question_text = self.parser.Qlist[start_idx:end_idx]
            
            # Convert to string, handling both strings and numbers
            question_str = ' '.join([str(word) for word in question_text])
            
            questions_dict[int(q_num)] = question_str
        
        return questions_dict
    
    def generate_random_pdfs(self, num_pdfs=10, questions_per_pdf=5, output_dir="generated_pdfs"):
        """
        Generate multiple PDFs with randomly selected questions.
        
        Args:
            num_pdfs: Number of PDFs to generate (default: 10)
            questions_per_pdf: Number of questions per PDF (default: 5)
            output_dir: Directory to save generated PDFs (default: "generated_pdfs")
        
        Returns:
            List of generated PDF filenames
        """
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        if len(self.questions) < questions_per_pdf:
            print(f"Warning: Only {len(self.questions)} questions available, but {questions_per_pdf} requested per PDF")
            questions_per_pdf = len(self.questions)
        
        generated_files = []
        all_question_numbers = list(self.questions.keys())
        
        # Track which combinations we've already used to ensure uniqueness
        used_combinations = set()
        
        for pdf_num in range(1, num_pdfs + 1):
            # Keep trying until we get a unique combination
            max_attempts = 100
            attempts = 0
            
            while attempts < max_attempts:
                # Randomly select questions (with replacement across PDFs)
                selected_questions = random.sample(all_question_numbers, questions_per_pdf)
                  # Sort for better readability
                
                # Create a tuple to check if this combination was used
                combination_tuple = tuple(selected_questions)
                
                # If this is a new combination, use it
                if combination_tuple not in used_combinations:
                    used_combinations.add(combination_tuple)
                    break
                
                attempts += 1
            
            # If we couldn't find a unique combination after many attempts, just use what we have
            if attempts >= max_attempts:
                print(f"Warning: Could not find unique combination for PDF {pdf_num}, using current selection")
            
            # Generate filename
            filename = os.path.join(output_dir, f"question_set_{pdf_num}.pdf")
            
            # Create the PDF
            self.create_pdf(filename, selected_questions, pdf_num)
            
            generated_files.append(filename)
            print(f"Generated: {filename} with questions {selected_questions}")
        
        return generated_files
    
    def create_pdf(self, filename, question_numbers, set_number):
        """
        Create a single PDF with specified questions.
        
        Args:
            filename: Output PDF filename
            question_numbers: List of question numbers to include
            set_number: The set number for the title
        """
        c = canvas.Canvas(filename, pagesize=letter)
        width, height = letter
        
        # Set up initial position
        y_position = height - 1 * inch
        margin = 1 * inch
        line_height = 14
        
        # Add title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(margin, y_position, f"Question Set #{set_number}")
        y_position -= 30
        
        # Add each question
        for q_num in question_numbers:
            question_text = self.questions[q_num]
            
            # Check if we need a new page
            if y_position < 2 * inch:
                c.showPage()
                y_position = height - 1 * inch
            
            # Draw question number
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y_position, f"Question {int(q_num)}:")
            y_position -= line_height + 5
            
            # Draw question text (wrap if necessary)
            c.setFont("Helvetica", 10)
            y_position = self.draw_wrapped_text(c, question_text, margin + 20, y_position, 
                                                width - 2 * margin - 20, line_height)
            
            y_position -= 20  # Space between questions
        
        c.save()
    
    def draw_wrapped_text(self, canvas_obj, text, x, y, max_width, line_height):
        """
        Draw text with word wrapping.
        
        Args:
            canvas_obj: ReportLab canvas object
            text: Text to draw
            x: X position
            y: Y position
            max_width: Maximum width before wrapping
            line_height: Height of each line
        
        Returns:
            New y position after drawing text
        """
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            if canvas_obj.stringWidth(test_line, "Helvetica", 10) <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        for line in lines:
            canvas_obj.drawString(x, y, line)
            y -= line_height
        
        return y
    
    def print_questions_summary(self):
        """Print a summary of all extracted questions"""
        print("\n" + "="*60)
        print("EXTRACTED QUESTIONS SUMMARY")
        print("="*60)
        print(f"Total questions found: {len(self.questions)}")
        print("\nQuestion numbers:", sorted(self.questions.keys()))
        print("\nFirst 100 characters of each question:")
        for q_num in sorted(self.questions.keys()):
            preview = self.questions[q_num][:100] + "..." if len(self.questions[q_num]) > 100 else self.questions[q_num]
            print(f"  Q{int(q_num)}: {preview}")
        print("="*60 + "\n")