# ClockIn Reminder ⏰

An automatic reminder to clock in/out. Around each of your work times, an alert
pops up on screen (with sound) telling you **the exact minute to register**.

So your entries don't always fall on the same minute, the program picks a random
time each day within **−6 to +6 minutes** of each base time.

- Runs **100% offline**, on your PC.
- **Installs nothing** beyond Python (uses only Windows' built-in notification and sound).
- Runs hidden in the background and can start together with Windows.

---

## 1. Requirement: Python

The only requirement is having **Python 3** installed.

To check, open **PowerShell** or **Command Prompt** and type:

```powershell
python --version
```

- If it shows something like `Python 3.14.0`, you're good. ✅
- If it errors ("not recognized"), install Python:
  1. Download it from <https://www.python.org/downloads/>
  2. **IMPORTANT:** in the installer, check the box **"Add Python to PATH"** before clicking Install.

---

## 2. Files

Keep all files together in the same folder:

| File | Purpose |
|---|---|
| `clockin_reminder.py` | The main program |
| `start_reminder.vbs` | Runs the program hidden (no window) |
| `instalar_inicializacao.ps1` | Makes it start with Windows |
| `desinstalar_inicializacao.ps1` | Removes it from startup |
| `ponto_log.txt` | Reminder history (created on first run) |
| `README.md` | This file |

---

## 3. Configure your settings

Open `clockin_reminder.py` in **Notepad** (right-click → Open with → Notepad)
and adjust the configuration block at the top:

```python
# Your work times (format "HH:MM", 24h)
WORK_TIMES = ["08:00", "12:00", "13:00", "17:00"]

# Random variation in minutes (plus and minus)
JITTER_MIN = 6

# Remind only on weekdays (Monday to Friday)?
WEEKDAYS_ONLY = True

# Alert language: "pt", "en" or "es"
LANG = "pt"
```

- **`WORK_TIMES`** → your clock-in/out times. Add as many as you want, each in
  quotes and separated by a comma.
- **`JITTER_MIN`** → how much the time can vary (6 = from −6 to +6 minutes).
- **`WEEKDAYS_ONLY`** → keep `True` to remind only Monday–Friday, or `False` to
  include weekends.
- **`LANG`** → language of the on-screen alert: `"pt"` (Portuguese), `"en"`
  (English) or `"es"` (Spanish).

Save the file after editing (Ctrl+S).

---

## 4. Test it

Before leaving it automatic, check that it works.

**Double-click** `start_reminder.vbs`. It runs hidden in the background. If you're
close to one of your times, the alert will show at the randomized minute.

To check without waiting for a scheduled time, open PowerShell **in the program
folder** and fire a test alert:

```powershell
python -c "import clockin_reminder as c; c.notify('08:00', '08:04')"
```

A **"Clock In!"** popup should appear on top of everything, with sound until you
click OK. If it shows, it's working. 🎉

> **Tip:** to watch the logs live while testing, run it in a terminal window with
> `python clockin_reminder.py` (close it with Ctrl+C).

---

## 5. Start with Windows (recommended)

This makes it launch on its own every time you log in to Windows, so you never
have to remember to open it.

1. **Right-click** `instalar_inicializacao.ps1`
2. Choose **"Run with PowerShell"**

Done. On your next login it starts automatically and hidden.

> If a PowerShell security warning appears, you can run it like this from a
> PowerShell window opened in the folder:
> ```powershell
> powershell -ExecutionPolicy Bypass -File .\instalar_inicializacao.ps1
> ```

### To disable auto-start

Right-click `desinstalar_inicializacao.ps1` → "Run with PowerShell".

---

## 6. Check if it's running / stop it

- **View history:** open `ponto_log.txt`. Every fired reminder is logged there
  with date and time.
- **Check if active:** open **Task Manager** (Ctrl+Shift+Esc), **Details** tab,
  and look for `pythonw.exe`.
- **Stop it now:** in Task Manager, select `pythonw.exe` and click **End task**.
  (It starts again on the next login if auto-start is enabled.)

---

## 7. Troubleshooting

| Problem | Solution |
|---|---|
| Nothing happens when clicking the `.vbs` | Make sure Python is installed with "Add to PATH". Test with `python --version`. |
| "python is not recognized" | Reinstall Python checking **Add Python to PATH**, or set the full path to `pythonw.exe` inside `start_reminder.vbs` (commented line at the top). |
| The popup doesn't come to the front | It uses "system modal" mode and already stays on top. If it hides behind a fullscreen game, minimize the game. |
| Want to change times later | Edit `WORK_TIMES` in `clockin_reminder.py`, save, and restart (end `pythonw.exe` and run the `.vbs` again). |

---

## How the randomization works

Each day, for every base time, the program picks an offset between −6 and +6
minutes. The alert shows **exactly at the randomized time** and displays that
same minute for you to register. Example day:

```
base 08:00  ->  alert and entry at 08:04
base 12:00  ->  alert and entry at 11:57
base 13:00  ->  alert and entry at 13:05
base 17:00  ->  alert and entry at 16:58
```

The next day, new times are drawn automatically.
