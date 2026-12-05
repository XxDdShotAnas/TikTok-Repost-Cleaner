
# 🎵 TikTok Repost Cleaner

A Python desktop application that helps you manage and remove your TikTok reposts using Selenium automation.

## ✨ Features

- 🖥️ Simple desktop GUI built with Tkinter.
- 🌐 Automatic Chrome browser launch.
- 🔐 Manual TikTok login for better account security.
- 🔎 Scan currently loaded repost video links.
- 🗑️ Attempt to remove reposts individually.
- 📊 Progress bar and activity logs.
- ⚠️ Confirmation before bulk removal.
- 🛑 Stops when a removal cannot be verified.

## 📸 How It Works

1. Launch the application.
2. Enter your TikTok username.
3. Open TikTok in Chrome.
4. Log in manually.
5. Navigate to your profile's Reposts tab.
6. Scan the loaded reposts.
7. Review the detected links.
8. Confirm and start the removal process.

## 🛠️ Requirements

- Windows 10 / 11
- Python 3.10+
- Google Chrome
- Internet connection

## 📥 Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/TikTok_Repost_Cleaner.git
```

Enter the project directory:

```bash
cd TikTok_Repost_Cleaner
```

Install dependencies:

```bash
py -m pip install -r requirements.txt
```

## 🚀 Usage

Run the application:

```bash
py main.py
```

## 📁 Project Structure

```text
TikTok_Repost_Cleaner/
│
├── main.py
├── browser.py
├── requirements.txt
└── README.md
```

## ⚠️ Important Notes

- TikTok may change its website structure, which can affect automation.
- The scanner only detects video links currently loaded on the page.
- Scroll through your Reposts tab and scan again to load additional videos.
- Removal is best-effort and is not guaranteed.
- CAPTCHA and OTP verification must be completed manually.
- Never share your TikTok password, OTP codes, or session cookies.
- Review your account after running the tool.

## 🔒 Security

This application does not require you to enter your TikTok password into the program. Login is performed manually through Chrome.

## ⚖️ Disclaimer

This is an independent, unofficial project and is not affiliated with, endorsed by, or sponsored by TikTok.

Use this tool responsibly and at your own risk. The developer is not responsible for account restrictions, unexpected changes, or unintended actions.

## 📜 License

MIT License
