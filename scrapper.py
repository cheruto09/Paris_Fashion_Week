
import os
import requests #download pdfs
import pdfplumber
def scrape_fashion_week():# definining our function scrape_fashion week
    #creating a folder paris_fashion_week in the local. exist_ok=True is for the code to not throw an error i it finds the folder exists
    os.makedirs('data/pdfs', exist_ok=True)
    pdf_urls = [{"url":"https://www.fhcm.paris/sites/default/files/w/files/final-calendar-pfw-menswear-fall-winter-2025-2026.pdf",
                     "filename":"menswear_fall_winter_2025_2026.pdf"},   # menswear fall/winter
                   {"url":"https://www.fhcm.paris/sites/default/files/w/files/final-calendar-haute-couture-week-spring-summer-2025_2_0.pdf",
                    "filename":"haute_couture_spring-summer_2025.pdf"},
                   {"url":"https://www.fhcm.paris/sites/default/files/w/files/paris-fashion-week-r-official-calendar-fw25-26_9-1.pdf",
                    "filename":"womenswear_autumn_winter_25_26.pdf"}, # women autumn/winter
                   {"url":"https://www.fhcm.paris/sites/default/files/w/files/official-calendar-pfw-r-menswear-ss26_7_0.pdf",
                    "filename":"menswear_spring_summer_2025_2026.pdf"}, #menswear spring/summer
                   {"url":"https://www.fhcm.paris/sites/default/files/w/files/official-calendar-haute-couture-week-fall-winter-2025-2026.pdf.pdf",
                    "filename":"haute_couture_fall_winter_2025_2026.pdf"},#haute-couture  fall/winter
                   {"url":"https://www.fhcm.paris/sites/default/files/w/files/paris-fashion-week-r-official-calendar-ss26_7.pdf",
                    "filename":"womenswear_spring_summer_25_26.pdf"}#women spring summer
                   ] 
    for pdf_item in pdf_urls:
        current_url = pdf_item["url"]
        current_filename = pdf_item["filename"] 
        #define where we want to save the pdf in computer,here the first is the folder name the second is name of file
        # and os.path.join builds a perect path
        save_path = os.path.join("data","pdfs" ,pdf_item["filename"])
        #use requests to directly download the file
        response = requests.get(pdf_item["url"])
         # this is  a safety net in that if pdf has any errors or problems I am notified,it ain't processed                                
        if response.status_code == 200:
         
        #open the file in write binary mode since it is pdf.
         with open(save_path, "wb") as f:
            #write the content of response(actual pdf data) into the file
            f.write(response.content)
        #confirm all is well with the files and savings by printing the save location
         print(f"Dont worry about me I am safe and sound at {current_filename}")
        else:
         print(f"Oops! I failed({response.status_code}): {current_filename} -{current_url}")
        
#run the function
scrape_fashion_week()
