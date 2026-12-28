import os

START_SEQUENCE = "\033[90m" #Ansi escape code  for grey text
END_SEQUENCE = "\033[0m"  #Ansi escape code for reset text color  
def log(text):
    if (os.getenv("DEBUG") or "").lower() == "true":
        print(f"    {START_SEQUENCE}{text}{END_SEQUENCE}")
        
 