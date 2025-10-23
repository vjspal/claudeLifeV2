# Mobile Integration Quick Start Guide

## Get Started in 30 Minutes

This guide helps you start building the mobile integration TODAY with the minimum viable setup.

---

## Phase 1A: API Backend (Week 1 - MVP)

### 1. Project Setup (5 minutes)

```bash
# Create API directory structure
mkdir -p src/api/{routes,services,middleware,utils}

# Install dependencies
npm install express cors jsonwebtoken dotenv node-cron
npm install --save-dev nodemon

# Create environment file
cat > .env << EOF
PORT=3001
JWT_SECRET=$(openssl rand -base64 32)
NODE_ENV=development
EOF
```

### 2. Create Basic Express Server (10 minutes)

**File: `src/api/server.js`**
```javascript
const express = require('express');
const cors = require('cors');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3001;

// Middleware
app.use(cors());
app.use(express.json());

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'healthy', timestamp: new Date().toISOString() });
});

// Routes
app.use('/api/checkins', require('./routes/checkins'));
app.use('/api/captures', require('./routes/captures'));

// Start server
app.listen(PORT, () => {
  console.log(`🚀 API server running on http://localhost:${PORT}`);
});
```

### 3. Create Quick Capture Endpoint (15 minutes)

**File: `src/api/routes/captures.js`**
```javascript
const express = require('express');
const router = express.Router();
const { execScript } = require('../utils/script-executor');

// Quick victory capture
router.post('/victory', async (req, res) => {
  try {
    const { text, tags = [] } = req.body;

    // Call existing add-victory script (simulated)
    const fs = require('fs').promises;
    const date = new Date();
    const filename = `victories/victories-${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}.md`;

    // Append to victories file
    const entry = `\n## ${date.toISOString().split('T')[0]} ${date.toLocaleTimeString()}\n${text}\nTags: ${tags.join(', ')}\n`;

    await fs.appendFile(filename, entry);

    res.json({
      success: true,
      message: 'Victory captured!',
      data: { text, tags, timestamp: date.toISOString() }
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Quick brain dump
router.post('/brain-dump', async (req, res) => {
  try {
    const { text, source = 'mobile' } = req.body;

    const fs = require('fs').promises;
    const date = new Date();
    const timestamp = date.toISOString().replace(/[:.]/g, '-').split('T');
    const dateStr = timestamp[0];
    const timeStr = timestamp[1].substring(0, 8);

    // Simple topic extraction (first 3 words)
    const topic = text.split(' ').slice(0, 3).join('-').toLowerCase();

    const filename = `journal/brain/braindump-${dateStr}-${timeStr}-${topic}.md`;

    const content = `---
date: ${dateStr}
time: ${timeStr.replace(/-/g, ':')}
type: braindump
source: ${source}
topic: ${topic}
status: raw
privacy: private
---

# Brain Dump: ${topic}

${text}

---
*Mobile capture - ${date.toISOString()}*
`;

    await fs.writeFile(filename, content);

    res.json({
      success: true,
      message: 'Brain dump saved!',
      data: { filename, topic }
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;
```

### 4. Test Your API (2 minutes)

```bash
# Start the server
node src/api/server.js

# Test in another terminal
curl http://localhost:3001/health

# Test victory capture
curl -X POST http://localhost:3001/api/captures/victory \
  -H "Content-Type: application/json" \
  -d '{"text": "Fixed critical bug in mobile API", "tags": ["coding", "debugging"]}'

# Test brain dump
curl -X POST http://localhost:3001/api/captures/brain-dump \
  -H "Content-Type: application/json" \
  -d '{"text": "Thinking about the mobile integration and how voice commands could work seamlessly"}'
```

### 5. Add to package.json

```json
{
  "scripts": {
    "api": "node src/api/server.js",
    "api:dev": "nodemon src/api/server.js"
  }
}
```

---

## Phase 1B: Simple Mobile UI (Week 2 - MVP)

### 1. Create React PWA (5 minutes)

```bash
npx create-react-app mobile-app
cd mobile-app
npm install axios
```

### 2. Create Quick Capture Component (20 minutes)

**File: `mobile-app/src/components/QuickCapture.jsx`**
```javascript
import { useState } from 'react';
import axios from 'axios';

const API_URL = 'http://localhost:3001/api';

export const QuickCapture = () => {
  const [text, setText] = useState('');
  const [type, setType] = useState('victory');
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const endpoint = type === 'victory'
        ? `${API_URL}/captures/victory`
        : `${API_URL}/captures/brain-dump`;

      const response = await axios.post(endpoint, { text });

      setMessage(response.data.message);
      setText('');

      // Clear message after 3 seconds
      setTimeout(() => setMessage(''), 3000);
    } catch (error) {
      setMessage('Error: ' + error.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="quick-capture">
      <h2>Quick Capture</h2>

      <div className="type-selector">
        <button
          className={type === 'victory' ? 'active' : ''}
          onClick={() => setType('victory')}
        >
          🏆 Victory
        </button>
        <button
          className={type === 'brain-dump' ? 'active' : ''}
          onClick={() => setType('brain-dump')}
        >
          🧠 Brain Dump
        </button>
      </div>

      <form onSubmit={handleSubmit}>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={
            type === 'victory'
              ? 'What did you accomplish?'
              : 'What's on your mind?'
          }
          rows={5}
          required
        />

        <button type="submit" disabled={loading || !text.trim()}>
          {loading ? 'Saving...' : 'Save'}
        </button>
      </form>

      {message && <div className="message">{message}</div>}
    </div>
  );
};
```

### 3. Basic Styling (5 minutes)

**File: `mobile-app/src/App.css`**
```css
.quick-capture {
  max-width: 600px;
  margin: 2rem auto;
  padding: 1.5rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.type-selector {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.type-selector button {
  flex: 1;
  padding: 0.75rem;
  border: 2px solid #e5e7eb;
  background: white;
  border-radius: 8px;
  cursor: pointer;
  font-size: 1rem;
}

.type-selector button.active {
  border-color: #3b82f6;
  background: #eff6ff;
}

textarea {
  width: 100%;
  padding: 0.75rem;
  border: 2px solid #e5e7eb;
  border-radius: 8px;
  font-size: 1rem;
  font-family: inherit;
  resize: vertical;
}

button[type="submit"] {
  width: 100%;
  padding: 0.75rem;
  background: #3b82f6;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  margin-top: 1rem;
}

button[type="submit"]:disabled {
  background: #9ca3af;
  cursor: not-allowed;
}

.message {
  margin-top: 1rem;
  padding: 0.75rem;
  background: #d1fae5;
  color: #065f46;
  border-radius: 8px;
  text-align: center;
}
```

### 4. Update App.js

```javascript
import './App.css';
import { QuickCapture } from './components/QuickCapture';

function App() {
  return (
    <div className="App">
      <header style={{ textAlign: 'center', padding: '2rem' }}>
        <h1>claudeLifeV2 Mobile</h1>
        <p>Quick capture for victories and brain dumps</p>
      </header>

      <QuickCapture />
    </div>
  );
}

export default App;
```

### 5. Run Both Together

```bash
# Terminal 1: API
npm run api:dev

# Terminal 2: Mobile UI
cd mobile-app
npm start
```

Visit `http://localhost:3000` and test quick capture!

---

## Next Steps

### Week 3: Add Voice Input

```javascript
// Add to QuickCapture.jsx
const [isRecording, setIsRecording] = useState(false);
const recognition = useRef(null);

useEffect(() => {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  if (SpeechRecognition) {
    recognition.current = new SpeechRecognition();
    recognition.current.continuous = false;
    recognition.current.lang = 'en-AU';

    recognition.current.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setText(prev => prev + ' ' + transcript);
    };
  }
}, []);

const startRecording = () => {
  if (recognition.current) {
    recognition.current.start();
    setIsRecording(true);
  }
};

const stopRecording = () => {
  if (recognition.current) {
    recognition.current.stop();
    setIsRecording(false);
  }
};

// Add button to UI
<button
  type="button"
  onClick={isRecording ? stopRecording : startRecording}
  className="voice-button"
>
  {isRecording ? '⏹ Stop' : '🎤 Voice'}
</button>
```

### Week 4: Add Check-ins

Create `src/api/routes/checkins.js` with morning/afternoon/evening endpoints.

### Week 5: Add TaskWarrior Integration

Create `src/api/services/taskwarrior-api.js` to wrap `task` CLI commands.

---

## Testing Checklist

- [ ] API server starts without errors
- [ ] Health check endpoint responds
- [ ] Victory capture creates file in `victories/`
- [ ] Brain dump creates file in `journal/brain/`
- [ ] Mobile UI connects to API
- [ ] Quick capture form works for victories
- [ ] Quick capture form works for brain dumps
- [ ] Success messages display correctly

---

## Troubleshooting

**API won't start:**
```bash
# Check if port 3001 is available
lsof -i :3001

# Kill existing process if needed
kill -9 <PID>
```

**Mobile UI can't connect to API:**
- Check CORS is enabled in server.js
- Verify API_URL in QuickCapture.jsx
- Check browser console for errors

**File write errors:**
- Ensure directories exist: `mkdir -p journal/brain victories`
- Check file permissions

---

## Calendar Integration

Once the basics work, add this to your schedule:

```javascript
// Add to your planning/data/day-YYYY-MM-DD.json
{
  "blocks": [
    {
      "title": "Mobile Integration Sprint",
      "startTime": "2025-10-25T09:00:00+11:00",
      "endTime": "2025-10-25T11:00:00+11:00",
      "description": "Phase 1A: API Backend MVP",
      "category": "development"
    }
  ]
}
```

Would you like me to create a calendar event for your first mobile integration sprint?

---

**Ready to code?** Start with Phase 1A steps 1-3, then test with curl commands!
