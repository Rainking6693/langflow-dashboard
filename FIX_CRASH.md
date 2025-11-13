# Fix Sevalla Web Process Crash

## The Problem

**Custom start command is EMPTY** → Container starts but doesn't know what to run → Crashes immediately

---

## Quick Fix

### Go to the "Update Web process" modal (Screenshot #4)

**Find the "Custom start command" field** (currently empty)

**Add this command:**
```bash
python -m langflow run --host 0.0.0.0 --port 7860
```

**Then click "Update process"** at the bottom

---

## Step-by-Step

1. **Go to your Sevalla dashboard**
2. **Click on your application** (LangFlow Genesis Dashboard)
3. **Click "Processes"** tab (left sidebar)
4. **Click on "Web process"**
5. **Find "Custom start command"** field
6. **Enter:**
   ```
   python -m langflow run --host 0.0.0.0 --port 7860
   ```
7. **Scroll down and click "Update process"**
8. **Application will auto-redeploy**

---

## Why This Happened

When using Dockerfile build method, Sevalla doesn't automatically detect the start command from the Dockerfile's `CMD` instruction. You need to specify it manually.

**The Dockerfile has:**
```dockerfile
CMD ["langflow", "run"]
```

**But Sevalla needs:**
```bash
python -m langflow run --host 0.0.0.0 --port 7860
```

---

## Expected Result

After adding the start command:

```
✅ Process updated
⏳ Redeploying...
✅ Container started
✅ Running: python -m langflow run --host 0.0.0.0 --port 7860
✅ Langflow starting...
✅ Server running on port 7860
✅ Health check passed
🎉 Application is live!
```

---

## Alternative Start Commands

If the above doesn't work, try one of these:

### Option 1 (Recommended):
```bash
python -m langflow run --host 0.0.0.0 --port 7860
```

### Option 2:
```bash
langflow run --host 0.0.0.0 --port 7860
```

### Option 3:
```bash
uvicorn langflow.main:app --host 0.0.0.0 --port 7860
```

---

## If It Still Crashes

Check the **Runtime logs** in Sevalla dashboard:

1. Click your application
2. Click "Logs" tab
3. Look for errors in the runtime logs

Common issues:
- ❌ Port mismatch (ensure 7860 everywhere)
- ❌ Missing environment variables
- ❌ Langflow not installed (Dockerfile build issue)

---

## Quick Test After Fix

Once deployed, test:

```powershell
# Test health check
curl https://langflow-genesis-dashboard-04859.sevalla.app/health_check

# Should return: {"status":"healthy"} or similar
```

If you get a response → **Success!** ✅

If you get 502/503 → Still deploying, wait 30 seconds

If crash persists → Check logs for specific error

---

## What To Do NOW

1. **Open Sevalla dashboard**
2. **Go to Processes → Web process**
3. **Add start command:** `python -m langflow run --host 0.0.0.0 --port 7860`
4. **Click Update process**
5. **Wait 1-2 minutes for redeploy**
6. **Test the URL**

Let me know what happens!
