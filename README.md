<div align="center">

# ▶ CreatorDash Pro

**Plan your path to YouTube monetization.**

A free, offline-friendly dashboard that shows how close you are to the YouTube Partner Program
requirements, and how many videos it will take to get there.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

<p align="center">
  <img src="<img width="1875" height="925" alt="Screenshot 2026-12-07 103624" src="https://github.com/user-attachments/assets/e2566d95-ecb0-4d76-9081-b1da0094c566" />
" alt="CreatorDash Pro, dark mode" width="49%">
  <img src="screenshots/light-mode.png" alt="CreatorDash Pro, light mode" width="49%">
</p>

---

## ✨ Features

- 🎬 **Long-form and Shorts goals**: 1,000 subscribers plus 4,000 watch hours (12 months), or 10M Shorts views (90 days)
- 🎛️ **Live simulator**: adjust views per video, average view duration, video length and upload schedule, and watch the numbers update instantly
- 📅 **Smart estimate**: how many videos and weeks you need, your target date, and which requirement is your bottleneck
- 📡 **Optional channel lookup**: pull your current subscriber count straight from the YouTube Data API
- 🌗 **Dark and light themes**
- 🖥️ **One-click desktop shortcut** (Windows): launch the app like any other program, with no terminal needed
- 🔒 **Runs 100% on your own PC**: nothing is uploaded anywhere

---

## 🚀 Quick start (Windows)

### 1. Install Python
Download **Python 3.9 or newer** from [python.org](https://www.python.org/downloads/).
During setup, tick **"Add python.exe to PATH"**.

### 2. Download CreatorDash Pro
Click the green **Code** button on this page, then **Download ZIP**, and extract it.
(Or with Git: `git clone https://github.com/YOUR-USERNAME/CreatorDash-Pro.git`)

### 3. Run it
Double-click **`run.bat`**.

The first run sets everything up automatically (about a minute). After that, your browser opens at
`http://127.0.0.1:5000` and you're ready to go. 🎉

### 4. (Optional) Add a desktop shortcut
Inside the app, click the **desktop shortcut button**. A **CreatorDash Pro** icon appears on your Desktop,
so next time you just double-click it.

---

## 🛠️ Manual setup (Windows, macOS, Linux)

```bash
git clone https://github.com/YOUR-USERNAME/CreatorDash-Pro.git
cd CreatorDash-Pro

python -m venv venv
# Windows:      venv\Scripts\activate
# macOS/Linux:  source venv/bin/activate

pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000>. (The desktop-shortcut button only works on Windows.)

---

## 📡 Optional: connect your YouTube channel

The channel lookup needs a free YouTube Data API key.

1. Go to the [Google Cloud Console](https://console.cloud.google.com/), create a project and enable **YouTube Data API v3**.
2. Create an **API key** under *APIs & Services → Credentials*.
3. Set it as an environment variable, then restart the app.

**Windows (PowerShell):**
```powershell
setx YT_API_KEY "your-api-key-here"
```
Close and reopen the terminal (or sign out and back in if you use the desktop shortcut).

**macOS / Linux:**
```bash
export YT_API_KEY="your-api-key-here"
```

Without a key everything else still works. You just type your subscriber count by hand.

> ⚠️ Never commit your API key to GitHub. This project reads it from an environment variable on purpose.

---

## 🧮 How the estimate works

| Goal | What it checks |
|---|---|
| **Long-form (YPP)** | 1,000 subscribers and 4,000 public watch hours in the last 365 days |
| **Shorts** | 1,000 subscribers and 10,000,000 public Shorts views in the last 90 days |

Watch time per video is estimated as:

```
views per video × video length × average retention
```

The app then divides what you still need by what one video brings in, and uses your upload schedule to
turn that into weeks and a target date. The goal rules live in one place (`PROGRAMS` in `app.py`),
so they are easy to update.

> **Note:** these are *estimates* based on the numbers you enter. YouTube sometimes changes its requirements,
> so always confirm on the official [YouTube Partner Program page](https://support.google.com/youtube/answer/72851).

---

## 📁 Project structure

```
CreatorDash-Pro/
├── app.py              # Flask backend (API + desktop shortcut)
├── templates/
│   └── index.html      # Single-page dashboard UI
├── screenshots/        # Images used in this README
├── requirements.txt
├── run.bat             # One-click launcher for Windows
├── LICENSE
└── README.md
```

---

## ❓ Troubleshooting

| Problem | Fix |
|---|---|
| `Python was not found` | Reinstall Python and tick **Add python.exe to PATH** |
| Browser doesn't open | Go to <http://127.0.0.1:5000> manually |
| Port 5000 is busy | Close the other program using it, or the app may already be running (check your browser tabs) |
| Channel lookup says *Set the YT_API_KEY environment variable first* | Follow the API key steps above, then restart the app |
| Setup fails on first run | Check your internet connection, delete the `venv` folder and run `run.bat` again |

---

## 🤝 Contributing

Ideas and pull requests are welcome! Open an [issue](../../issues) to report a bug or suggest a feature.

## 📄 License

Released under the [MIT License](LICENSE).

---

<div align="center">

Made with ❤️ for content creators. If it helped you, drop a ⭐ on the repo!

</div>
