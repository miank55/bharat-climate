# 🚀 Quick Start Guide for Tomorrow

## ✅ Everything is Ready for Your HR Demo!

All servers are closed. When you come back tomorrow, follow these simple steps:

═══════════════════════════════════════════════════════════════════════

## 📋 STEP-BY-STEP TO START

### Step 1: Open Two Terminals

Open **Command Prompt** or **PowerShell** (2 windows)

---

### Step 2: Start FastAPI Backend (Terminal 1)

```bash
cd "c:\Users\mayan\OneDrive\Desktop\bharat climate testing\bharat-climate-main\bharat-climate-main"
python -m uvicorn mcp_server.main:app --host 0.0.0.0 --port 8000
```

**Wait for:** `✓ All services initialized successfully`

---

### Step 3: Start Next.js Frontend (Terminal 2)

```bash
cd "c:\Users\mayan\OneDrive\Desktop\bharat climate testing\bharat-climate-main\bharat-climate-main\ui"
npm run dev
```

**Wait for:** `✓ Ready in ...ms`

---

### Step 4: Open Your Browser

**Main UI:** http://localhost:3000

**API Docs (optional):** http://localhost:8000/docs

---

## 🎬 QUICK DEMO (5 minutes)

1. Go to: http://localhost:3000
2. Select: **Heatwave** → **Maharashtra** → **Mumbai**
3. Click: **🎲 Use Demo Heatwave Image**
4. Click: **▶ Run Analysis**
5. Show the results!

---

## 📁 IMPORTANT FILES TO READ

Before recording, read these files:

1. **NEXTJS_UI_GUIDE.md** ⭐ - Complete UI guide
2. **RECORDING_CHECKLIST.md** - Recording preparation
3. **NARRATION_SCRIPT.txt** - What to say during demo

---

## 🎯 WHAT YOU HAVE

### Working Components:
- ✅ FastAPI Backend (Python)
- ✅ Next.js Frontend (React/TypeScript)
- ✅ 4 Pages (Image Analysis, History, Hotspots, Advisory)
- ✅ Demo Image Generator
- ✅ File Upload
- ✅ All bugs fixed!

### Documentation:
- ✅ Complete recording guides
- ✅ Word-by-word narration scripts
- ✅ Troubleshooting solutions
- ✅ Technical details

---

## 💡 TIPS FOR TOMORROW

### Before Starting:
- [ ] Read NEXTJS_UI_GUIDE.md
- [ ] Read RECORDING_CHECKLIST.md
- [ ] Test the demo once (practice run)
- [ ] Prepare your recording software
- [ ] Turn off notifications

### During Recording:
- Speak slowly and clearly
- Let pages load fully
- Use the demo button (faster)
- Show all 4 pages
- Mention the tech stack

---

## 🚨 IF SOMETHING DOESN'T WORK

### FastAPI won't start:
```bash
# Check if port is in use
netstat -ano | findstr :8000

# Kill the process if needed
taskkill /PID <process_id> /F
```

### Next.js won't start:
```bash
# Check if port is in use
netstat -ano | findstr :3000

# Kill the process if needed
taskkill /PID <process_id> /F
```

### Path error appears:
- Already fixed! The `.env.local` file has the correct path
- Just restart the Next.js server

---

## 📞 QUICK REFERENCE

### URLs:
- **Main UI:** http://localhost:3000
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

### Commands:
```bash
# Terminal 1 (Backend)
cd "c:\Users\mayan\OneDrive\Desktop\bharat climate testing\bharat-climate-main\bharat-climate-main"
python -m uvicorn mcp_server.main:app --host 0.0.0.0 --port 8000

# Terminal 2 (Frontend)
cd "c:\Users\mayan\OneDrive\Desktop\bharat climate testing\bharat-climate-main\bharat-climate-main\ui"
npm run dev
```

### Stop Servers:
Press `Ctrl + C` in each terminal

---

## 🎉 YOU'RE ALL SET!

Everything is configured and ready to go. Tomorrow:

1. Start both servers (2 commands)
2. Open http://localhost:3000
3. Follow the demo guide
4. Record your impressive presentation!

**Good luck with your HR demo! 🌟**

**See you tomorrow! 👋**

═══════════════════════════════════════════════════════════════════════

**Created:** May 21, 2026
**Status:** ✅ All systems ready
**Next Step:** Start servers and begin recording!
