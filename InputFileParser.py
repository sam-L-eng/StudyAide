from pypdf import PdfReader

class fileParser:

    def __init__(self, fNumber):
        
        self.Qlist = []
        self.qNumber = []
        self.fNumber = fNumber
        self.upperbound = None  # Store upperbound as instance variable
        self.lowerbound = None  # Store lowerbound as instance variable
        self.main()
        pass

    def main(self):

        reader = PdfReader(self.fNumber)
        number_of_Pages = len(reader.pages)


        for i in range(0, number_of_Pages):
            try: 
                page = reader.pages[i]              #The purpose of this try except block is to take all the data from all pages 
                text = page.extract_text()

                words = text.split()
                
                for i in range(len(words)):             # making it possible to manipulate values from the pdf by adding to a list
                    self.Qlist.append(words[i])

            except: 
                pass

        # isolating the question number (should work not matter how many questions: AS LONG AS IT IS IN THE APROPRIATE FORMAT)

        for i in self.Qlist:                                     #for loop that looks through all words within the values stored into Qlist (i --> words)
            for a in i:                                     #for loop that looks through all letters of the words in Qlist (a --> letters)
                if a == ".":                                
                    try:                                        
                        repint = float(i[i.index(a)-1])         #Attempts to change the value of a from a string to a float
                        self.Qlist[self.Qlist.index(i)] = repint          # IF IT WORKS, redefine repint as the value of Qlist found at a
                        self.qNumber.append(repint)                  # and append it to the qNumber list ( A list of the questions number )
                                                                # This will work as a bookmark for us to move forward or backwards between the list
                    except:                                     
                        pass

        # Only calculate bounds if we found questions
        if self.qNumber:
            upperbound = max(self.qNumber)                           # min / max only works if the list is populated (Hence the location of the functions)
            lowerbound = min(self.qNumber)                           # I like to think of it like a 2nd main phase like in magic

            if lowerbound == float(0):                              ############################ (qNumber Cleaner) #######################
                self.qNumber.remove(lowerbound)      # [Removing technical values found in the question]
                if self.qNumber:  # Check if list still has elements after removal
                    lowerbound = min(self.qNumber)
            
            # Store as instance variables so UI can access them
            self.upperbound = upperbound
            self.lowerbound = lowerbound
        else:
            # If no questions found, set bounds to 0
            self.upperbound = 0
            self.lowerbound = 0

        return self.Qlist, self.qNumber, self.upperbound, self.lowerbound     # Returning all values defined in the previous program