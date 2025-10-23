# Mobile Integration Strategy for claudeLifeV2

## Executive Summary

Transform claudeLifeV2 into a fully accessible mobile experience that maintains ADD-optimized workflows while enabling on-the-go productivity. This strategy leverages existing voice integration, Google Calendar sync, and TaskWarrior to create a seamless mobile-desktop ecosystem.

**Target Timeline**: 3-month phased rollout
**Primary Goal**: Quick capture, check-ins, and task execution from mobile devices
**Success Metric**: 80% of daily interactions possible from mobile within 6 months

---

## Current State Analysis

### Existing Infrastructure
✅ **Voice Assistant**: Python-based STT/TTS with command mapping
✅ **Google Calendar MCP**: Event creation and sync
✅ **TaskWarrior**: CLI task management with API potential
✅ **Slash Commands**: 40+ documented workflow commands
✅ **File-Based System**: Markdown files with YAML frontmatter
✅ **Scripts Ecosystem**: 60+ JavaScript/Node.js automation scripts

### Gap Analysis
❌ **Mobile UI**: No mobile-optimized interface
❌ **Mobile API**: Scripts not exposed as REST/GraphQL endpoints
❌ **Push Notifications**: No time-based reminders for check-ins
❌ **Offline Support**: Requires network for most operations
❌ **Mobile Voice**: Voice assistant is desktop-only (Python)
❌ **Quick Capture**: No instant entry for victories/tasks/brain dumps

---

## Mobile Architecture Design

### Option 1: Progressive Web App (PWA) - **RECOMMENDED**

**Why PWA?**
- Single codebase for desktop + mobile
- No app store approval delays
- Leverage existing web technologies
- Instant updates without app store review
- Works offline with service workers
- Push notifications supported
- Can be "installed" on mobile home screen

**Tech Stack:**
```
Frontend: React/Vue + Tailwind CSS
Backend API: Express.js (wraps existing scripts)
State Management: Zustand/Redux
Voice: Web Speech API (browser native)
Offline: Service Workers + IndexedDB
Calendar: Google Calendar API (existing MCP)
Tasks: TaskWarrior REST API wrapper
Auth: OAuth2 for Google + local token storage
```

### Option 2: React Native App

**Pros:**
- True native feel
- Better offline support
- Native voice integration
- Background task execution
- Better push notification control

**Cons:**
- Two codebases (iOS + Android)
- App store dependencies
- Slower iteration cycle
- Higher maintenance cost

**Recommendation**: Start with PWA, migrate to React Native if needed in 2026.

---

## Phase 1: Mobile API Backend (2 weeks)

### Objective
Expose existing script functionality as REST API endpoints.

### Implementation

#### 1.1 Create Express API Server
```javascript
// src/api/server.js
const express = require('express');
const cors = require('cors');
const app = express();

// Middleware
app.use(cors());
app.use(express.json());
app.use('/api/auth', require('./routes/auth'));
app.use('/api/checkins', require('./routes/checkins'));
app.use('/api/tasks', require('./routes/tasks'));
app.use('/api/planning', require('./routes/planning'));
app.use('/api/victories', require('./routes/victories'));
app.use('/api/brain-dumps', require('./routes/brain-dumps'));
app.use('/api/calendar', require('./routes/calendar'));
app.use('/api/pomodoro', require('./routes/pomodoro'));

app.listen(3001, () => console.log('API running on :3001'));
```

#### 1.2 Key API Endpoints

**Check-ins:**
```
POST /api/checkins/morning
POST /api/checkins/afternoon
POST /api/checkins/evening
POST /api/checkins/end-of-day
GET  /api/checkins/today
GET  /api/checkins/status
```

**Tasks:**
```
GET    /api/tasks/pending
GET    /api/tasks/:id
POST   /api/tasks
PUT    /api/tasks/:id/complete
DELETE /api/tasks/:id/abandon
POST   /api/tasks/:id/pomodoro/start
```

**Quick Capture:**
```
POST /api/victories
POST /api/brain-dumps
POST /api/brain-dumps/voice (Base64 audio)
```

**Planning:**
```
GET  /api/planning/today
GET  /api/planning/week
POST /api/planning/day
GET  /api/planning/blocks/current
```

**Recommendations:**
```
GET /api/recommend (context-aware command suggestions)
```

#### 1.3 Wrapper Scripts

Create API route handlers that call existing scripts:

```javascript
// src/api/routes/checkins.js
const { execScript } = require('../utils/script-executor');

router.post('/morning', async (req, res) => {
  try {
    const result = await execScript('afternoon-checkin.js', {
      wakeTime: req.body.wakeTime,
      energyLevel: req.body.energyLevel,
      sleepQuality: req.body.sleepQuality,
      intentions: req.body.intentions
    });
    res.json({ success: true, data: result });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});
```

#### 1.4 Authentication

Simple token-based auth for mobile app:

```javascript
// src/api/middleware/auth.js
const jwt = require('jsonwebtoken');

const authenticateToken = (req, res, next) => {
  const token = req.header('Authorization')?.split(' ')[1];
  if (!token) return res.status(401).json({ error: 'Access denied' });

  try {
    const verified = jwt.verify(token, process.env.JWT_SECRET);
    req.user = verified;
    next();
  } catch (error) {
    res.status(400).json({ error: 'Invalid token' });
  }
};
```

### Deliverables
- [ ] Express API server with 20+ endpoints
- [ ] Script execution wrapper utilities
- [ ] Basic JWT authentication
- [ ] API documentation (Swagger/OpenAPI)
- [ ] Postman collection for testing

---

## Phase 2: Core Mobile UI (3 weeks)

### Objective
Build mobile-optimized PWA with essential workflows.

### 2.1 PWA Foundation

**Structure:**
```
src/mobile/
├── public/
│   ├── manifest.json          # PWA manifest
│   ├── service-worker.js      # Offline support
│   └── icons/                 # App icons (multiple sizes)
├── src/
│   ├── components/
│   │   ├── CheckIn/           # Check-in workflows
│   │   ├── QuickCapture/      # Victory/brain dump/task entry
│   │   ├── TaskList/          # TaskWarrior view
│   │   ├── Planning/          # Day planner view
│   │   ├── Pomodoro/          # Timer with notifications
│   │   └── Recommend/         # Smart command suggestions
│   ├── screens/
│   │   ├── Home.jsx           # Dashboard
│   │   ├── CheckIns.jsx       # Check-in hub
│   │   ├── Tasks.jsx          # Task management
│   │   ├── Planning.jsx       # Planning views
│   │   └── Settings.jsx       # Config + sync status
│   ├── hooks/
│   │   ├── useApi.js          # API client
│   │   ├── useOffline.js      # Offline queue
│   │   └── useNotifications.js # Push notifications
│   └── utils/
│       ├── api.js             # API wrapper
│       ├── storage.js         # IndexedDB wrapper
│       └── sync.js            # Background sync
```

### 2.2 Key Mobile Screens

#### Home Dashboard
```
┌─────────────────────────────┐
│   Good morning, Robert! 🌅  │
│   7:42 AM • Friday          │
├─────────────────────────────┤
│ 📋 Today's Focus Block:      │
│    Boot.dev: Learn Arrays    │
│    9:00 AM - 11:00 AM        │
│    [Start Pomodoro] ▶️        │
├─────────────────────────────┤
│ ✅ Pending Tasks: 3          │
│ 🎯 Daily Pomodoros: 0/8     │
│ 🏆 Victories Today: 0       │
├─────────────────────────────┤
│ Quick Actions:               │
│ [☀️ Morning Check-in]        │
│ [🧠 Brain Dump]              │
│ [✨ Add Victory]             │
│ [📅 Plan Day]                │
└─────────────────────────────┘
```

#### Check-in Flow (Swipeable Cards)
```
┌─────────────────────────────┐
│   Morning Check-in ☀️         │
│   Step 1 of 6                │
├─────────────────────────────┤
│ What time did you wake up?   │
│                              │
│  [ 6:00 AM ▼ ]               │
│                              │
│ How's your energy? (1-5)     │
│  ●●●○○                       │
│                              │
│ Sleep quality? (1-5)         │
│  ●●●●○                       │
│                              │
│        [Next →]              │
└─────────────────────────────┘
```

#### Quick Capture (Voice + Text)
```
┌─────────────────────────────┐
│   Quick Capture              │
├─────────────────────────────┤
│ [🏆 Victory] [🧠 Brain Dump] │
│ [✅ Task]    [📝 Note]       │
├─────────────────────────────┤
│                              │
│  Type or speak...            │
│                              │
│  🎤 [Tap to record]          │
│                              │
│ #add #bootdev #learning      │
│                              │
│      [Cancel] [Save ✓]       │
└─────────────────────────────┘
```

#### Pomodoro Timer
```
┌─────────────────────────────┐
│   Pomodoro Focus 🎯          │
├─────────────────────────────┤
│                              │
│        ⏰ 24:37              │
│                              │
│    ◐◐◐◐◑○○○                 │
│    Session 1 of 8            │
│                              │
│ Task: Fix authentication bug │
│                              │
│     [⏸ Pause] [⏹ Stop]       │
│                              │
│ Next: 5 min break            │
└─────────────────────────────┘
```

### 2.3 Offline Support

**Service Worker Strategy:**
```javascript
// public/service-worker.js
const CACHE_NAME = 'claudelife-v1';
const OFFLINE_QUEUE = 'offline-operations';

// Cache shell resources
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll([
        '/',
        '/index.html',
        '/static/css/main.css',
        '/static/js/main.js',
        '/manifest.json'
      ]);
    })
  );
});

// Network-first, fallback to cache
self.addEventListener('fetch', (event) => {
  if (event.request.method === 'GET') {
    event.respondWith(
      fetch(event.request)
        .then((response) => {
          // Clone and cache successful responses
          const responseClone = response.clone();
          caches.open(CACHE_NAME).then((cache) => {
            cache.put(event.request, responseClone);
          });
          return response;
        })
        .catch(() => {
          return caches.match(event.request);
        })
    );
  } else {
    // Queue POST/PUT/DELETE for later
    event.respondWith(queueOfflineOperation(event.request));
  }
});

// Background sync when online
self.addEventListener('sync', (event) => {
  if (event.tag === 'sync-operations') {
    event.waitUntil(syncOfflineQueue());
  }
});
```

**Offline Queue:**
```javascript
// src/utils/offline-queue.js
import { openDB } from 'idb';

const QUEUE_DB = 'offline-queue';

export const queueOperation = async (operation) => {
  const db = await openDB(QUEUE_DB, 1, {
    upgrade(db) {
      db.createObjectStore('operations', { autoIncrement: true });
    }
  });

  await db.add('operations', {
    ...operation,
    timestamp: Date.now(),
    synced: false
  });

  // Register background sync
  if ('serviceWorker' in navigator && 'sync' in ServiceWorkerRegistration.prototype) {
    const registration = await navigator.serviceWorker.ready;
    await registration.sync.register('sync-operations');
  }
};

export const syncQueue = async () => {
  const db = await openDB(QUEUE_DB, 1);
  const operations = await db.getAll('operations');

  for (const op of operations) {
    if (!op.synced) {
      try {
        await fetch(op.url, {
          method: op.method,
          headers: op.headers,
          body: op.body
        });

        await db.put('operations', { ...op, synced: true });
      } catch (error) {
        console.error('Sync failed:', op, error);
      }
    }
  }
};
```

### Deliverables
- [ ] PWA with installable manifest
- [ ] 5 core screens (Home, Check-ins, Tasks, Planning, Settings)
- [ ] Quick capture with voice/text input
- [ ] Offline queue with background sync
- [ ] Responsive design for phones + tablets
- [ ] Dark mode support

---

## Phase 3: Voice Integration (2 weeks)

### Objective
Enable voice commands and dictation on mobile devices.

### 3.1 Web Speech API Integration

**Browser-Native Voice Recognition:**
```javascript
// src/hooks/useVoiceCommand.js
import { useState, useEffect } from 'react';

export const useVoiceCommand = (onCommand) => {
  const [isListening, setIsListening] = useState(false);
  const [recognition, setRecognition] = useState(null);

  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (SpeechRecognition) {
      const recognizer = new SpeechRecognition();
      recognizer.continuous = true;
      recognizer.interimResults = true;
      recognizer.lang = 'en-AU'; // Australian English for Robert

      recognizer.onresult = (event) => {
        const transcript = Array.from(event.results)
          .map(result => result[0].transcript)
          .join('');

        // Detect commands
        const command = detectCommand(transcript);
        if (command) {
          onCommand(command, transcript);
          recognizer.stop();
        }
      };

      recognizer.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsListening(false);
      };

      setRecognition(recognizer);
    }
  }, [onCommand]);

  const startListening = () => {
    if (recognition) {
      recognition.start();
      setIsListening(true);
    }
  };

  const stopListening = () => {
    if (recognition) {
      recognition.stop();
      setIsListening(false);
    }
  };

  return { isListening, startListening, stopListening };
};

// Command detection
const COMMAND_MAP = {
  'morning checkin': 'morning-checkin',
  'afternoon checkin': 'afternoon-checkin',
  'evening checkin': 'evening-checkin',
  'brain dump': 'brain-dump',
  'add victory': 'add-victory',
  'plan day': 'plan-day',
  'start pomodoro': 'pomodoro-start',
  'add task': 'task-add'
};

const detectCommand = (transcript) => {
  const lower = transcript.toLowerCase();
  for (const [trigger, command] of Object.entries(COMMAND_MAP)) {
    if (lower.includes(trigger)) {
      return command;
    }
  }
  return null;
};
```

**Voice Response (Text-to-Speech):**
```javascript
// src/hooks/useVoiceResponse.js
export const useVoiceResponse = () => {
  const speak = (text) => {
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = 'en-AU';
      utterance.rate = 0.9; // Slightly slower for clarity
      utterance.pitch = 1.0;
      window.speechSynthesis.speak(utterance);
    }
  };

  return { speak };
};
```

### 3.2 Voice-First UI Components

**Voice Button Component:**
```javascript
// src/components/VoiceButton.jsx
import { useVoiceCommand } from '../hooks/useVoiceCommand';
import { useVoiceResponse } from '../hooks/useVoiceResponse';

export const VoiceButton = ({ onCommand }) => {
  const { speak } = useVoiceResponse();
  const { isListening, startListening, stopListening } = useVoiceCommand(
    (command, transcript) => {
      speak(`Processing ${command}`);
      onCommand(command, transcript);
    }
  );

  return (
    <button
      onClick={isListening ? stopListening : startListening}
      className={`voice-button ${isListening ? 'listening' : ''}`}
    >
      {isListening ? '🎤 Listening...' : '🎤 Tap to speak'}
    </button>
  );
};
```

### 3.3 Hybrid Voice Architecture

For better reliability, combine Web Speech API with server-side fallback:

```
Mobile Device:
  ↓ (Speech input)
Web Speech API → Local command detection
  ↓ (If confidence < 80%)
Upload to server → Python voice assistant (existing)
  ↓ (Fallback processing)
Return command result
```

### Deliverables
- [ ] Web Speech API integration
- [ ] Voice command detection (10+ commands)
- [ ] Text-to-speech responses
- [ ] Hybrid voice architecture with fallback
- [ ] Voice-optimized UI components

---

## Phase 4: Push Notifications (1 week)

### Objective
Time-based reminders for check-ins and scheduled activities.

### 4.1 PWA Push Notifications

**Server Setup:**
```javascript
// src/api/services/notifications.js
const webpush = require('web-push');

// VAPID keys for secure push
const vapidKeys = {
  publicKey: process.env.VAPID_PUBLIC_KEY,
  privateKey: process.env.VAPID_PRIVATE_KEY
};

webpush.setVapidDetails(
  'mailto:robert@example.com',
  vapidKeys.publicKey,
  vapidKeys.privateKey
);

// Subscribe user
const subscribe = async (req, res) => {
  const subscription = req.body;
  // Save to database
  await saveSubscription(subscription);
  res.status(201).json({});
};

// Send notification
const sendNotification = async (subscription, payload) => {
  try {
    await webpush.sendNotification(subscription, JSON.stringify(payload));
  } catch (error) {
    console.error('Push notification error:', error);
  }
};

// Scheduled notifications
const scheduleCheckinReminders = () => {
  // Morning check-in: 7:00 AM
  cron.schedule('0 7 * * *', async () => {
    const subscriptions = await getActiveSubscriptions();
    subscriptions.forEach(sub => {
      sendNotification(sub, {
        title: '☀️ Good morning!',
        body: 'Ready for your morning check-in?',
        data: { command: 'morning-checkin' }
      });
    });
  });

  // Afternoon check-in: 12:00 PM
  cron.schedule('0 12 * * *', async () => {
    const subscriptions = await getActiveSubscriptions();
    subscriptions.forEach(sub => {
      sendNotification(sub, {
        title: '🌤️ Midday check-in',
        body: 'How's your energy? Quick afternoon check-in!',
        data: { command: 'afternoon-checkin' }
      });
    });
  });

  // Evening check-in: 6:00 PM
  cron.schedule('0 18 * * *', async () => {
    const subscriptions = await getActiveSubscriptions();
    subscriptions.forEach(sub => {
      sendNotification(sub, {
        title: '🌆 Evening wrap-up',
        body: 'Time to review your day!',
        data: { command: 'evening-checkin' }
      });
    });
  });

  // End of day: 11:00 PM
  cron.schedule('0 23 * * *', async () => {
    const subscriptions = await getActiveSubscriptions();
    subscriptions.forEach(sub => {
      sendNotification(sub, {
        title: '🌙 End of day checkout',
        body: 'Final reflection and tomorrow planning',
        data: { command: 'end-of-day-checkout' }
      });
    });
  });
};
```

**Client Setup:**
```javascript
// src/utils/notifications.js
export const registerPushNotifications = async () => {
  if ('serviceWorker' in navigator && 'PushManager' in window) {
    try {
      const registration = await navigator.serviceWorker.ready;

      const subscription = await registration.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: urlBase64ToUint8Array(VAPID_PUBLIC_KEY)
      });

      // Send subscription to server
      await fetch('/api/notifications/subscribe', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(subscription)
      });

      return true;
    } catch (error) {
      console.error('Push notification registration failed:', error);
      return false;
    }
  }
  return false;
};
```

### 4.2 Smart Notification Schedule

**Adaptive Timing:**
```javascript
// Analyze user patterns to optimize notification timing
const optimizeNotificationTiming = async (userId) => {
  const history = await getCheckinHistory(userId);

  // Find most common check-in times
  const morningAvg = calculateAverageTime(history, 'morning');
  const afternoonAvg = calculateAverageTime(history, 'afternoon');
  const eveningAvg = calculateAverageTime(history, 'evening');

  // Adjust notifications to match user habits
  return {
    morning: morningAvg || '07:00',
    afternoon: afternoonAvg || '12:00',
    evening: eveningAvg || '18:00',
    endOfDay: '23:00' // Fixed for consistency
  };
};
```

### 4.3 Pomodoro Notifications

```javascript
// Notify when pomodoro completes
const notifyPomodoroComplete = (type, nextAction) => {
  const messages = {
    pomodoro: {
      title: '✅ Pomodoro complete!',
      body: `Great focus! Time for a ${nextAction} break.`,
      actions: [
        { action: 'break', title: 'Start break' },
        { action: 'continue', title: 'Keep working' }
      ]
    },
    break: {
      title: '⏰ Break over',
      body: 'Ready to start your next pomodoro?',
      actions: [
        { action: 'start', title: 'Start next session' },
        { action: 'skip', title: 'Take longer break' }
      ]
    }
  };

  return new Notification(messages[type].title, {
    body: messages[type].body,
    actions: messages[type].actions,
    requireInteraction: true,
    vibrate: [200, 100, 200]
  });
};
```

### Deliverables
- [ ] Push notification service with VAPID keys
- [ ] Scheduled check-in reminders (4x daily)
- [ ] Pomodoro timer notifications
- [ ] Smart timing based on user patterns
- [ ] Notification preferences UI

---

## Phase 5: Calendar & Task Sync (2 weeks)

### Objective
Bidirectional sync between mobile app, Google Calendar, and TaskWarrior.

### 5.1 Calendar Integration

**Wrapper for Google Calendar MCP:**
```javascript
// src/api/services/calendar-sync.js
const { GoogleCalendarMCP } = require('./google-calendar-mcp');

class CalendarSyncService {
  constructor() {
    this.gcal = new GoogleCalendarMCP();
  }

  // Create event from day plan block
  async createBlockEvent(block) {
    const event = {
      summary: block.title,
      description: block.description,
      start: { dateTime: block.startTime, timeZone: 'Australia/Sydney' },
      end: { dateTime: block.endTime, timeZone: 'Australia/Sydney' },
      reminders: {
        useDefault: false,
        overrides: [
          { method: 'popup', minutes: 10 }
        ]
      }
    };

    const created = await this.gcal.createEvent(event);

    // Store mapping
    await this.storeSyncMapping({
      blockId: block.id,
      calendarEventId: created.id,
      source: 'claudelife'
    });

    return created;
  }

  // Sync TaskWarrior task to calendar
  async syncTaskToCalendar(task) {
    if (task.scheduled) {
      const event = {
        summary: `Task: ${task.description}`,
        start: { dateTime: task.scheduled, timeZone: 'Australia/Sydney' },
        end: {
          dateTime: addMinutes(task.scheduled, task.estimatedMinutes || 60),
          timeZone: 'Australia/Sydney'
        },
        extendedProperties: {
          private: {
            taskUuid: task.uuid,
            source: 'taskwarrior'
          }
        }
      };

      return await this.gcal.createEvent(event);
    }
  }

  // Bidirectional sync
  async performSync() {
    // Get calendar events
    const calendarEvents = await this.gcal.listEvents({
      timeMin: new Date().toISOString(),
      timeMax: addDays(new Date(), 7).toISOString()
    });

    // Get TaskWarrior tasks
    const tasks = await this.getTasks();

    // Get Day plan blocks
    const blocks = await this.getDayPlanBlocks();

    // Sync logic...
    for (const block of blocks) {
      if (!block.calendarEventId) {
        await this.createBlockEvent(block);
      }
    }

    for (const task of tasks) {
      if (task.scheduled && !task.calendarEventId) {
        await this.syncTaskToCalendar(task);
      }
    }
  }
}
```

### 5.2 TaskWarrior Mobile API

**REST wrapper for TaskWarrior CLI:**
```javascript
// src/api/services/taskwarrior-api.js
const { exec } = require('child_process');
const util = require('util');
const execPromise = util.promisify(exec);

class TaskWarriorAPI {
  async listTasks(filter = 'status:pending') {
    const { stdout } = await execPromise(`task ${filter} export`);
    return JSON.parse(stdout);
  }

  async addTask(description, options = {}) {
    let cmd = `task add "${description}"`;

    if (options.project) cmd += ` project:${options.project}`;
    if (options.priority) cmd += ` priority:${options.priority}`;
    if (options.due) cmd += ` due:${options.due}`;
    if (options.scheduled) cmd += ` scheduled:${options.scheduled}`;
    if (options.tags) cmd += ` +${options.tags.join(' +')}`;

    const { stdout } = await execPromise(cmd);

    // Extract UUID from output
    const match = stdout.match(/Created task (\d+)/);
    if (match) {
      const taskId = match[1];
      const tasks = await this.listTasks(`id:${taskId}`);
      return tasks[0];
    }
  }

  async completeTask(uuid) {
    await execPromise(`task ${uuid} done`);
    return { success: true };
  }

  async startTask(uuid) {
    await execPromise(`task ${uuid} start`);
    return { success: true };
  }

  async stopTask(uuid) {
    await execPromise(`task ${uuid} stop`);
    return { success: true };
  }

  async abandonTask(uuid, reason) {
    await execPromise(`task ${uuid} modify status:deleted`);

    // Log abandonment insight
    await this.logAbandonment(uuid, reason);

    return { success: true };
  }
}

module.exports = new TaskWarriorAPI();
```

### 5.3 Unified Mobile Task View

**Combine calendar + tasks + day plan:**
```javascript
// src/api/routes/unified-view.js
router.get('/timeline/today', async (req, res) => {
  try {
    const today = new Date();
    const startOfDay = startOfDayFn(today);
    const endOfDay = endOfDayFn(today);

    // Get all sources
    const [calendarEvents, tasks, dayPlan] = await Promise.all([
      calendarService.getEvents(startOfDay, endOfDay),
      taskWarriorAPI.listTasks('status:pending scheduled:today'),
      planningService.getDayPlan(formatDate(today))
    ]);

    // Merge into timeline
    const timeline = mergeTimeline({
      calendarEvents,
      tasks,
      dayPlanBlocks: dayPlan?.blocks || []
    });

    res.json({ timeline });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Merge logic
function mergeTimeline({ calendarEvents, tasks, dayPlanBlocks }) {
  const items = [];

  // Add calendar events
  calendarEvents.forEach(event => {
    items.push({
      type: 'calendar',
      id: event.id,
      title: event.summary,
      startTime: event.start.dateTime,
      endTime: event.end.dateTime,
      source: 'google-calendar'
    });
  });

  // Add day plan blocks
  dayPlanBlocks.forEach(block => {
    items.push({
      type: 'timeblock',
      id: block.id,
      title: block.title,
      startTime: block.startTime,
      endTime: block.endTime,
      taskUuid: block.taskUuid,
      source: 'day-plan'
    });
  });

  // Add scheduled tasks
  tasks.filter(t => t.scheduled).forEach(task => {
    items.push({
      type: 'task',
      id: task.uuid,
      title: task.description,
      startTime: task.scheduled,
      estimatedDuration: task.estimatedMinutes || 60,
      priority: task.priority,
      project: task.project,
      source: 'taskwarrior'
    });
  });

  // Sort by time
  return items.sort((a, b) =>
    new Date(a.startTime) - new Date(b.startTime)
  );
}
```

### Deliverables
- [ ] Calendar sync service with bidirectional updates
- [ ] TaskWarrior REST API wrapper
- [ ] Unified timeline view (calendar + tasks + day plan)
- [ ] Conflict resolution for overlapping events
- [ ] Sync status UI with last sync timestamp

---

## Mobile UI/UX Design Principles

### ADD-Optimized Mobile Patterns

1. **One-Tap Actions**
   - Primary actions always visible
   - No buried menus for common tasks
   - Gesture shortcuts (swipe, long-press)

2. **Minimal Input Fields**
   - Voice-first for long text
   - Smart defaults based on context
   - Auto-complete for repeated entries

3. **Visual Progress**
   - Clear completion percentages
   - Streak counters for motivation
   - Animated checkmarks for dopamine hits

4. **Interruption Recovery**
   - Auto-save all inputs
   - Resume partial entries
   - Clear "where was I?" indicators

5. **Time Awareness**
   - Show current time block prominently
   - Next action recommendations
   - Time remaining in current activity

### Design System

**Color Palette:**
```css
:root {
  --primary: #3B82F6;        /* Blue - focus */
  --success: #10B981;        /* Green - victories */
  --warning: #F59E0B;        /* Amber - breaks */
  --danger: #EF4444;         /* Red - overdue */
  --background: #F9FAFB;     /* Light gray */
  --card: #FFFFFF;           /* White */
  --text: #111827;           /* Dark gray */
  --text-muted: #6B7280;     /* Medium gray */
}

@media (prefers-color-scheme: dark) {
  :root {
    --background: #111827;
    --card: #1F2937;
    --text: #F9FAFB;
    --text-muted: #9CA3AF;
  }
}
```

**Typography:**
```css
.heading-xl { font-size: 2rem; font-weight: 700; }
.heading-lg { font-size: 1.5rem; font-weight: 600; }
.heading-md { font-size: 1.25rem; font-weight: 600; }
.body-lg { font-size: 1.125rem; font-weight: 400; }
.body { font-size: 1rem; font-weight: 400; }
.body-sm { font-size: 0.875rem; font-weight: 400; }
.caption { font-size: 0.75rem; font-weight: 500; }
```

**Spacing:**
```css
.space-xs { margin: 0.25rem; }
.space-sm { margin: 0.5rem; }
.space-md { margin: 1rem; }
.space-lg { margin: 1.5rem; }
.space-xl { margin: 2rem; }
```

---

## Deployment Strategy

### Development Environment

```bash
# Local development
npm run dev:api      # Start API server on :3001
npm run dev:mobile   # Start PWA on :3000

# Both together
npm run dev
```

### Production Deployment

**Option 1: Single VPS (Recommended for MVP)**
```
DigitalOcean/Hetzner VPS ($10-20/month)
├── Nginx (reverse proxy)
├── Node.js API (:3001)
├── React PWA (served by Nginx)
├── SQLite (for metadata)
└── Google Calendar MCP
```

**Setup Script:**
```bash
#!/bin/bash
# deploy-mobile.sh

# Install dependencies
apt update && apt install -y nginx nodejs npm

# Clone repo
git clone https://github.com/robert/claudeLifeV2.git /opt/claudelife
cd /opt/claudelife

# Install packages
npm install

# Build PWA
npm run build:mobile

# Configure nginx
cat > /etc/nginx/sites-available/claudelife << 'EOF'
server {
  listen 80;
  server_name mobile.claudelife.app;

  # Redirect to HTTPS
  return 301 https://$server_name$request_uri;
}

server {
  listen 443 ssl http2;
  server_name mobile.claudelife.app;

  ssl_certificate /etc/letsencrypt/live/mobile.claudelife.app/fullchain.pem;
  ssl_certificate_key /etc/letsencrypt/live/mobile.claudelife.app/privkey.pem;

  # PWA
  location / {
    root /opt/claudelife/build;
    try_files $uri $uri/ /index.html;
  }

  # API
  location /api {
    proxy_pass http://localhost:3001;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection 'upgrade';
    proxy_set_header Host $host;
    proxy_cache_bypass $http_upgrade;
  }
}
EOF

ln -s /etc/nginx/sites-available/claudelife /etc/nginx/sites-enabled/
systemctl restart nginx

# Start API with PM2
npm install -g pm2
pm2 start src/api/server.js --name claudelife-api
pm2 save
pm2 startup

echo "Deployment complete! Visit https://mobile.claudelife.app"
```

**Option 2: Serverless (Future)**
- Frontend: Vercel/Netlify (free tier)
- API: AWS Lambda + API Gateway
- Database: DynamoDB or Supabase
- Higher complexity, better scalability

---

## Security Considerations

### Authentication & Authorization

```javascript
// JWT token with short expiry
const generateToken = (userId) => {
  return jwt.sign({ userId }, process.env.JWT_SECRET, {
    expiresIn: '24h'
  });
};

// Refresh token for long sessions
const generateRefreshToken = (userId) => {
  return jwt.sign({ userId, type: 'refresh' }, process.env.REFRESH_SECRET, {
    expiresIn: '30d'
  });
};

// Secure token storage
localStorage.setItem('token', token);
localStorage.setItem('refreshToken', refreshToken);
```

### Data Privacy

1. **Local-First Storage**
   - Sensitive data stays in IndexedDB
   - Only sync metadata to server
   - Encrypt brain dumps locally

2. **HTTPS Only**
   - Force SSL/TLS for all API calls
   - Certificate pinning for mobile app

3. **Rate Limiting**
   ```javascript
   const rateLimit = require('express-rate-limit');

   const limiter = rateLimit({
     windowMs: 15 * 60 * 1000, // 15 minutes
     max: 100 // limit each IP to 100 requests per windowMs
   });

   app.use('/api/', limiter);
   ```

---

## Testing Strategy

### Mobile Testing Checklist

**Device Testing:**
- [ ] iPhone (iOS Safari)
- [ ] Android (Chrome)
- [ ] Tablet (iPad + Android)
- [ ] Desktop browser (fallback)

**Feature Testing:**
- [ ] Check-in flows on all devices
- [ ] Voice commands (Web Speech API)
- [ ] Offline mode + sync when online
- [ ] Push notifications
- [ ] Calendar sync
- [ ] Task management
- [ ] Pomodoro timer with notifications
- [ ] Dark mode

**Performance:**
- [ ] First load < 3 seconds
- [ ] Offline load < 1 second
- [ ] API response < 500ms
- [ ] Voice recognition latency < 2 seconds

### Automated Testing

```javascript
// E2E tests with Playwright
const { test, expect } = require('@playwright/test');

test.describe('Mobile Check-in Flow', () => {
  test('complete morning check-in on mobile', async ({ page }) => {
    await page.goto('https://mobile.claudelife.app');

    // Login
    await page.fill('[name="email"]', 'robert@example.com');
    await page.fill('[name="password"]', 'testpass');
    await page.click('button[type="submit"]');

    // Navigate to morning check-in
    await page.click('text=Morning Check-in');

    // Fill form
    await page.selectOption('[name="wakeTime"]', '07:00');
    await page.click('[aria-label="Energy level 4"]');
    await page.click('[aria-label="Sleep quality 3"]');
    await page.fill('[name="intentions"]', 'Complete 2 pomodoros on Boot.dev');

    // Submit
    await page.click('text=Complete Check-in');

    // Verify success
    await expect(page.locator('text=Check-in saved')).toBeVisible();
  });
});
```

---

## Success Metrics & KPIs

### User Engagement
- **Daily Active Users (DAU)**: Target 1 (Robert) → consistent daily use
- **Check-in Completion Rate**: >80% (3+ check-ins per day)
- **Voice Command Usage**: >30% of interactions
- **Offline Usage**: >20% of sessions start offline

### Performance
- **API Response Time**: p95 < 500ms
- **PWA Load Time**: First Contentful Paint < 2s
- **Voice Recognition Accuracy**: >90%
- **Sync Success Rate**: >98%

### System Health
- **API Uptime**: >99.5%
- **Push Notification Delivery**: >95%
- **Calendar Sync Accuracy**: 100% (zero conflicts)
- **Data Loss Events**: 0

---

## Budget & Timeline

### 3-Month Implementation Plan

| Phase | Duration | Key Deliverables | Risk |
|-------|----------|-----------------|------|
| Phase 1: API Backend | 2 weeks | 20+ REST endpoints, auth, script wrappers | Low |
| Phase 2: Core UI | 3 weeks | PWA, 5 screens, offline support | Medium |
| Phase 3: Voice | 2 weeks | Web Speech API, command detection | Medium |
| Phase 4: Notifications | 1 week | Push notifications, cron jobs | Low |
| Phase 5: Sync | 2 weeks | Calendar + TaskWarrior integration | High |
| **Total** | **10 weeks** | **Fully functional mobile system** | **Medium** |

### Cost Estimate

**Infrastructure:**
- VPS (DigitalOcean/Hetzner): $10-20/month
- Domain (mobile.claudelife.app): $12/year
- SSL Certificate (Let's Encrypt): Free
- Push notification service (Firebase): Free tier
- **Total: ~$15/month**

**Development Time:**
- Robert's time: ~60 hours over 3 months
- No external contractors
- **Total: $0 (self-developed)**

**Opportunity Cost:**
- Time invested: 60 hours
- Alternative: More Boot.dev lessons (15 modules)
- **Trade-off: Real-world mobile development experience**

---

## Risk Mitigation

### Technical Risks

| Risk | Impact | Likelihood | Mitigation |
|------|--------|-----------|------------|
| Voice API browser compatibility | High | Medium | Fallback to text input, hybrid architecture |
| Offline sync conflicts | Medium | High | Last-write-wins with conflict resolution UI |
| Calendar API rate limits | Medium | Low | Batch operations, local caching |
| TaskWarrior CLI performance | Low | Medium | Cache frequently accessed tasks |
| PWA installation friction | Medium | Medium | Clear onboarding, benefits explanation |

### Product Risks

| Risk | Impact | Likelihood | Mitigation |
|------|--------|-----------|------------|
| Mobile UI too complex for ADD | High | Medium | User testing, progressive disclosure |
| Voice commands too slow | Medium | Low | Optimize detection, show loading states |
| Notification overload | Medium | High | Smart scheduling, user preferences |
| Battery drain from voice | Low | Medium | Optimize speech recognition, manual toggle |

---

## Future Enhancements (Post-MVP)

### 6-Month Roadmap

**Q1 2026: Mobile Optimization**
- [ ] Widgets for iOS/Android home screen
- [ ] Apple Watch complication (current time block)
- [ ] Siri/Google Assistant shortcuts
- [ ] Biometric authentication (Face ID, fingerprint)

**Q2 2026: AI Features**
- [ ] Smart task prioritization (ML-based)
- [ ] Predictive check-in questions (based on patterns)
- [ ] Auto-categorization of brain dumps
- [ ] Voice tone analysis for energy detection

**Q3 2026: Social Features**
- [ ] Share victories with accountability partners
- [ ] Public skill progress page
- [ ] Weekly digest emails
- [ ] Integration with LinkedIn (auto-post victories)

**Q4 2026: Enterprise Readiness**
- [ ] Multi-user support (family accounts)
- [ ] Team rituals and shared calendars
- [ ] Export/import data (GDPR compliance)
- [ ] API for third-party integrations

---

## Conclusion

This mobile integration strategy transforms claudeLifeV2 from a desktop-only system into a comprehensive mobile-desktop ecosystem optimized for ADD workflows. The phased approach minimizes risk while delivering value early.

**Next Steps:**
1. **Review this document** with user for feedback and prioritization
2. **Set up development environment** (API server + PWA scaffold)
3. **Start Phase 1** (Mobile API Backend) this week
4. **Calendar event for mobile integration** - block 2-hour weekly sprints

**Key Success Factors:**
- Maintain ADD-optimized simplicity on mobile
- Voice-first reduces friction for quick capture
- Offline support ensures reliability
- Existing integrations (calendar, tasks) provide foundation
- Iterative development with weekly user testing

**Portfolio Value:**
This project demonstrates:
- Full-stack mobile development (PWA)
- REST API design and implementation
- Real-time sync patterns
- Voice interface design
- Calendar/task integration
- Progressive enhancement strategy

Perfect addition to Robert's AI engineering portfolio for 2026 job search!

---

**Document Version**: 1.0
**Last Updated**: 2025-10-24
**Author**: Claude Code + Robert
**Status**: Ready for Implementation
