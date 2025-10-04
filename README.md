# Jarvis AI Assistant 🤖

A sophisticated voice-controlled AI assistant built in Python that can perform various tasks including web automation, content generation, speech recognition, and system control.

## 🌟 Features

- **Voice Control** - Natural language voice commands
- **Web Automation** - Open/close applications and websites
- **Content Generation** - AI-powered content writing
- **Image Generation** - Create images using Stable Diffusion
- **Real-time Search** - Web search functionality
- **System Control** - Manage system volume and basic functions


## 🛠️ Technologies Used

- Python 3.x
- Selenium WebDriver
- Speech Recognition
- Groq AI API
- Hugging Face API
- PyQt for GUI
- BeautifulSoup4
- AppOpener

## 📋 Prerequisites

- Python 3.10 or higher [Python 3.10 or higher](https://www.python.org/downloads/)
- Chrome Browser (Beta version for speech recognition)
- Internet connection
- Windows OS (primary support)

## ⚙️ Installation
pip install -r Requirements.txt

## Create an .env file and add this all 
Username=YourName
Assistantname=Jarvis
InputLanguage=en-US
GroqAPIKey=your_groq_api_key
HuggingFaceAPIKey=your_huggingface_api_key

## Download ChromeDriver matching your Chrome Beta version
Download [Chrome Beta](https://www.google.com/chrome/beta/)
Place it in the specified path 

## How to run
first run "python .\Backend\auth_server.py"
then run in other terminal "python .\Main.py"

## 🎯 Available Commands

### 🌐 Web & Apps
```bash
"open instagram"              # Opens Instagram in browser
"open facebook"              # Opens Facebook in browser
"open youtube"               # Opens YouTube
"open whatsapp"              # Opens WhatsApp Web
"open notepad"              # Opens Notepad application
"close notepad"             # Closes Notepad

"play shape of you"         # Plays specific song on YouTube
"play beethoven"           # Plays music by specific artist
"youtube search cats"      # Searches YouTube for cats


"content write a sick leave application"
"content write a job application"
"content write a poem about nature"

"google search python programming"
"youtube search cooking recipes"
"youtube search tutorial python"

"generate image of a cat playing piano"
"generate image sunset on beach"
"generate image futuristic city"


"system volume up"          # Increase volume
"system volume down"        # Decrease volume
"system mute"              # Mute audio
"system unmute"            # Unmute audio


Note: Speak commands clearly and wait for the assistant's response before giving the next command.