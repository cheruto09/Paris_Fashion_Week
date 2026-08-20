
import pdfplumber
import json
import re
import os


def words_to_lines(words,x_min,x_max):

        # x_min and x_max define the strict column boundary
    # any word outside this range gets ignored even if it's in our list
    lines = [] # line we building
    current_line = [] # temporarily holds words to the line we currently building
    current_top = None #remembers the top position of the value we buildig.set as  none since we haven't started any line yet
    for word in words: # loop every single word
            #case UNO.Is this the first word we have seen then the current top is None
            # strictly enforce column boundary
        # if this word's x0 is outside our column range, skip it
            if word['x0'] < x_min or word['x0'] >= x_max:
             continue
            is_first_word = current_top is None
            # case B is  this word's top position close to the current line's top? 
            #if answer is yes it belongs to the same line
            is_same_line =False # default assumption a starting point that the words are not same line
            # this next block checks if we have a reason to change assumption
            if current_top is not None: # assume current_top has a value
                gap = abs(word['top']-current_top) #abs stands for absolute value.diff between 2 numbers always positive regardless of direction.
                if gap < 2: # the difference between the two top less than 2
                    is_same_line =True # they belong to the same line the words
            # based on the the following two checks
            if is_first_word or is_same_line:
                current_line.append(word)# add thw word  to the current line
                current_top = word['top'] # update the top to the current line
                 # the current  top value is now at its most recent position
            # this word belongs to a NEW line
        # so first, save the line we just finished building
            else:
                words_text = []  #temporaryempty list cause currrent line holds a lot of junk that we do not need
                for w in current_line: # ;loop through every word  dict
                    words_text.append(w['text']) # grab only the text
                full_line_text = ' '.join(words_text)     # ← outside loop (runs once after) ## join them with space sin between
                lines.append({   
                                           # ← outside loop (runs once after)
                  'text': full_line_text,
                  'top': current_line[0]['top']
                })
                    
                    #start a fresh line with this new word.#the one where the gap was too big
                current_line =[word]
                current_top = word['top']
# the new line it is unfinished, the one which has the new word.lets us finish and save
    if current_line:
              words_text = [] # empty list
              for w in current_line: # loop through every word
                  words_text.append(w['text']) # grab  text only
              full_line_text = ' '.join(words_text)     # ← outside loop (runs once after) ## join them with space sin between
              lines.append({   
                                           # ← outside loop (runs once after)
                  'text': full_line_text,
                  'top': current_line[0]['top']
              })
    return lines
""" the next lines of code are to establish which lines belong to the same record. 
A record here meaning which lines when put together
belong to the same group/block/sentence"""
def lines_to_records(lines):
    records = [] # empty list of the record we building
    current_record = [] # empty listwhich collects the lines as we group them
    previous_top = None # a default settting since for the first line
    for line in lines:
        if previous_top is not None: # there is an actual line and it is not the first line
            gap = abs(line['top'] - previous_top) # calculate the difference of the current line top and previous top
            if gap >10:
                records_text = [] # empty list to save the text in lines
                for w in current_record:
                    records_text. append(w['text']) # addd only text values to record_text
                full_record = ' '.join(records_text)# jioin all the text extracted from lines that belong to same group
                records.append({ 
                    "record": full_record,
                    "top" : current_record[0]['top']
                })
                current_record = [line] # start on a new record with this line
             
            else: #the gap is small<10
             
             current_record.append(line) #add line to list
        else:  

        # we in the if previous_top is not none loop.we proving our default wrong .all the
        # lines are referred to as line from first to hundreth sice we in the for line in lines loop in general.so as far 
        # we concerned ,since we dealing with the first line here..still be line
        # this else is for what if it is the first line that has no previous _top     
         current_record.append(line) #BUILDING THE FIRST LINE
        previous_top = line['top'] #update the position of top.rather the update memory to this line's position
   #save the very last record when loop ends.#  this is for the record in the pdf that has no record after it
    if current_record:
     records_text = [] # empty list
     for w in current_record: # loop every line
        records_text.append(w['text']) #extract only text
     full_record = ' '.join(records_text) #join the lines with spaces
     records.append({ #save the record and update the position of top in memory
        'record': full_record,
        'top': current_record[0]['top']
     })
    return records #send back records to whoever called function
"""this function cleans out the junk text that was detected .clean the junk out of the output
FOR CONTEXT:junk here are the words on the side of the banner of the pdf and the header""" 

def is_junk(records_text):
     if'*' in records_text: #one characteristics of the junk output was it had asteriks on some words
        return True
     if len(records_text)<15: #second, it had 11 characters maximum,so choose 15 characters as a safe net
        return True         
     return False #a default if things do not work out

#main function# opens PDF, splits into columns,
# runs helpers per column, returns all records
def parse_calender(pdf_filename):
    # open the PDF folder and pick the pdf .this method allows for future pdfs to be added and extracted automatically
    with pdfplumber.open(f"data/pdfs/{pdf_filename}") as pdf:
        page = pdf.pages[0]
        words = page.extract_words() # represents all the words in the pdf
    #define column assigning an empty list.The list is since the loop will be rumnning we will be collecting words until runs into error
    # define exactly where each day's column starts and ends
    # these are x0 ranges — horizontal positions on the page
    # (x_min, x_max) — a word belongs to this column if x_min <= word x0 < x_max
 
    column_boundaries = {
        'Tuesday':   (140, 250),
        'Wednesday': (250, 360),
        'Thursday':  (360, 470),
        'Friday':    (470, 580),
        'Saturday':  (580, 690),  
        'Sunday':    (690, 819)
    }
    columns ={
       'Tuesday': [],
       'Wednesday': [],
       'Thursday': [],
       'Friday': [],
       'Saturday': [],
       'Sunday' : []
    }
    for word in words:
      if word['x0'] < 144 or word ['x0'] > 819:
        continue  # skip this word, go to next
#dividing the words into columns using x0 ranges
      if 140 <= word ['x0']< 250:
        columns['Tuesday'] .append(word) # add word to the end of the list
      elif 250 <= word ['x0'] < 360:
        columns['Wednesday'] .append(word)
      elif 360 <=word['x0'] < 470:
        columns['Thursday'] .append(word)
      elif 470 <= word ['x0'] < 580:
        columns['Friday'] .append(word)
      elif 580 <= word['x0'] < 690: 
         columns['Saturday'] .append(word)
      elif word['x0'] >= 690:
         columns['Sunday'] .append(word)
    # add this temporarily after your column splitting loop
# to check what's actually inside the Wednesday bucket
      
    all_records = [] #accumulate all the records collected after grouped into columns
    """looping through the dictionaryfor both the key(dayname)
    and the values(wordlist). the .items is how I am able to achieve
    this looping
    """
    for day,words in columns.items(): 
       if not words: # skipping all junks
          continue
       # get this column's exact x boundaries
        # we pass these into words_to_lines so it can enforce them strictly
       x_min, x_max = column_boundaries[day]
       #STEP 1:  group words into lines #reusing their functions
       # get this column's exact x boundaries
        # we pass these into words_to_lines so it can enforce them strictly
       lines = words_to_lines(words,x_min,x_max)
       #STEP 2: group into records 
       #reusing their functions which they wrapped in
       records = lines_to_records(lines)
       # STEP 3: clean and attach day label to each record
       for record in records:
       #thneede to get rid of Official Calendar header in the ouput.
       #it was attached to couple of  words to form string
        cleaned = record['record'].replace("Official Calendar", "").strip() #cleaned is the output that is refined that means the official calendar not there
        if is_junk(cleaned): # pass if the output is trash
          continue
        #record['day'] = day # adding a third key to the existing output that is day: name.# before we had records:words and top: value
        record['record'] = cleaned  # replace the existing version of records with the clean one
        all_records.append(record) # add all the records to all_records
    return all_records

''' this block we calling parse_calender and instead of calling it once;
#we call it once per pdf in a loop and combine results in the variable records'''
# a funct to retrieve the pdf files in the folder
def get_pdf_filenames():
   pdf_folder = "data/pdfs" # the exact folder the pdfs reside
   all_files = os.listdir(pdf_folder) # return a list of all the files inside the pdf folder
   pdf_files=[f for f in all_files if f.endswith (".pdf")] # store only files that end with .pdf in the folder
   return pdf_files # now we have the pdfs
def get_category(pdf_filename):
   category = pdf_filename . replace(".pdf", "")
   category = category.replace("-", "_")
   category = category.replace("autumn", "fall")   
   return category
   
pdf_files = get_pdf_filenames() # run the funct and store results in pdf_files
records = [] #an empty list thatv will store all the data each pdf runs.store all 6 pdf 
for pdf_filename in pdf_files: # looping in each file
   print(f"Parsing {pdf_filename}...")
   file_records = parse_calender(pdf_filename) # running parse _calender and  sore in file _records
   category = get_category(pdf_filename)
   print(f"Category: {category}")
   for record in file_records:
      record['category'] = category
   records.extend(file_records) # add each individual record from pdf to combined list one at a time

'''The date cleanup is due cause it it is a header and it had dates assined to it which is meant for the houses'''
#this is a regex for date .the partern is Word,Word number +letters
date_pattern = re.compile(r'^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)')
def is_date_header(text):
    return bool(date_pattern.match(text))#returns true if text start with a day of the week name
final_records = [] #the records after the date on headers removed
current_date = None
for record in records:
    if is_date_header(record['record']):
       current_date =record['record']#save the date to memory under current_date
    else:
       #attach the remembered date to house record
       record['date'] =current_date# adding a new key date to the record so that it reflects the saved dates
       final_records.append(record)
""" the function for regex
here we using regex to split the records 
into house,time and show type"""
def split_record(regex_records): # defining the func and pass the parameter
    pattern = r'^(.+?)\s+(\d{1,2}:\d{2}(?:\s*-\s*\d{1,2}:\d{2})?)\s+(.+)$'#layout the regex pattern
    match = re.match(pattern, regex_records)# find what checks out the pattern above in the records
    if match: # if a successful match
        house, time, show_type = match.groups()# assign all the matched data to their keys
        return {
            "house": house.strip(),
            "time": time.strip(),
            "show_type": show_type.strip()
        }
    else:
        return None  # flag records that didn't match, so you can inspect them  
structured_records=[]  #list of the new records after regex
for record in final_records: #summoning each record under final_record
   result = split_record(record['record']) # run the regex funct and store result
   if result: #the successful records
      result['date'] =record.get('date')
      result['category']= record.get('category')
      structured_records.append(result)  #apply and add to all records under structured records 
#for record in structured_records: 
   #record.pop('top', None)      
print("\n=== CLEAN RECORDS ===\n")
for record in structured_records:
   print(record)
   print("---")
with open("data/raw/paris_fw_2025_2026.json", "w",encoding="utf-8")as f:
   json.dump(structured_records, f, indent=2, ensure_ascii=False)
print(f"\nSaved {len(final_records)} records to data/raw/paris_fw_2025_2026.json")