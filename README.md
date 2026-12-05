# TikTok Repost Cleaner

A Windows desktop helper using Python, Tkinter and Selenium.

## Requirements
- Windows 10/11
- Python 3.10 or newer
- Google Chrome

## Run
1. Extract the ZIP.
2. Open PowerShell in the extracted folder.
3. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

4. Start the app:

   ```powershell
   py main.py
   ```

## Use
1. Enter your TikTok username without `@`.
2. Click **Open TikTok & Login**.
3. Sign in manually in Chrome. Complete any verification yourself.
4. Open your profile and select the **Reposts** tab manually.
5. Return to the app and click **Scan Reposts**.
6. Review the number found, then click **Remove All Reposts** and confirm.

## Important limitations
- TikTok changes its web interface frequently. The selectors used here may stop working.
- The scan only sees video links currently loaded in the page. Scroll down the Reposts tab and scan again to load more.
- The app stops when it cannot identify or verify a removal control. It does not bypass CAPTCHA, OTP, login protections, or rate limits.
- This is best-effort browser automation, not an official TikTok feature. Test cautiously and review the account after each run.
- Never put your TikTok password, OTP, or session cookies into this project. Login is manual.
