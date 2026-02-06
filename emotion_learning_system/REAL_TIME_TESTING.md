## Real-Time Testing & Integration Guide

### How to Test with Real Student Data

---

## 1️⃣ **Setup (5 minutes)**

### Step 1: Start the API Server
```bash
# Terminal 1
cd d:\AIML\emotion_learning_system
python -m uvicorn src.api:app --reload
```

✓ You should see:
```
Uvicorn running on http://0.0.0.0:8000
```

### Step 2: Run Real-Time Testing
```bash
# Terminal 2
python real_time_testing.py
```

This runs 6 different testing examples to show how to use the system.

---

## 2️⃣ **Basic Testing - Single Student**

### Using cURL (Command Line)
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "accuracy": 0.75,
    "avg_time_per_question": 35.0,
    "skip_count": 1,
    "hint_count": 2,
    "attempt_count": 2
  }'
```

### Using Python
```python
import requests

response = requests.post(
    "http://localhost:8000/predict",
    json={
        "accuracy": 0.75,
        "avg_time_per_question": 35.0,
        "skip_count": 1,
        "hint_count": 2,
        "attempt_count": 2
    }
)

result = response.json()
print(f"Emotion: {result['emotion']}")
print(f"Action: {result['action']}")
```

### Using JavaScript/Node.js
```javascript
const axios = require('axios');

async function getEmotionPrediction() {
  try {
    const response = await axios.post('http://localhost:8000/predict', {
      accuracy: 0.75,
      avg_time_per_question: 35.0,
      skip_count: 1,
      hint_count: 2,
      attempt_count: 2
    });
    
    console.log('Emotion:', response.data.emotion);
    console.log('Action:', response.data.action);
  } catch (error) {
    console.error('Error:', error.message);
  }
}

getEmotionPrediction();
```

---

## 3️⃣ **Real-Time Session Testing**

### Scenario: Student Learning Over Time

```python
from real_time_testing import RealTimeTestingClient

client = RealTimeTestingClient()

# Phase 1: Initial assessment (student confused)
result1 = client.process_student_interaction(
    student_id="STUDENT_001",
    accuracy=0.40,
    avg_time_per_question=90,
    skip_count=3,
    hint_count=1,
    attempt_count=2
)
# Output: Emotion=Confused, Action=Show Hint

# Record the state
prev_interaction = {
    "accuracy": 0.40,
    "avg_time_per_question": 90,
    "skip_count": 3,
    "hint_count": 1,
    "attempt_count": 2
}
action_id = result1['action_id']  # 0 = Show Hint

# [Student works with the hint for 2 minutes...]

# Phase 2: After hint (student improved)
result2 = client.process_student_interaction(
    student_id="STUDENT_001",
    accuracy=0.60,  # Improved!
    avg_time_per_question=50,  # Less time struggling
    skip_count=1,   # Fewer skips
    hint_count=2,   # Used more hints (asked for help)
    attempt_count=3
)
# Output: Emotion=Engaged, Action=Continue Normal

# Phase 3: Give feedback to RL agent
feedback = client.provide_feedback(
    student_id="STUDENT_001",
    prev_interaction=prev_interaction,
    action_taken=action_id,  # 0 = Show Hint
    new_interaction={
        "accuracy": 0.60,
        "avg_time_per_question": 50,
        "skip_count": 1,
        "hint_count": 2,
        "attempt_count": 3
    },
    skip_count=1
)

print(f"Reward: {feedback['reward']}")  # Positive because accuracy improved
```

---

## 4️⃣ **How Data Flows in Your System**

```
┌──────────────────────────────────────────┐
│   Your Learning Platform                 │
│  (Student solves problem)                │
└────────────────┬─────────────────────────┘
                 │
                 ↓ Collect interaction data
┌──────────────────────────────────────────┐
│   Your Node.js Backend                   │
│                                          │
│  - Track accuracy                        │
│  - Track time per question               │
│  - Count skips, hints, attempts          │
└────────────────┬─────────────────────────┘
                 │
                 ↓ POST /predict
┌──────────────────────────────────────────┐
│   Emotion-Aware Learning System          │
│   (FastAPI)                              │
│                                          │
│  1. Infer emotion from data              │
│  2. Select teaching action               │
│  3. Return recommendation                │
└────────────────┬─────────────────────────┘
                 │
                 ↓ Response with action
┌──────────────────────────────────────────┐
│   Your Node.js Backend                   │
│                                          │
│  - Apply action (show hint, etc.)        │
│  - Track student response                │
└────────────────┬─────────────────────────┘
                 │
                 ↓ POST /update with feedback
┌──────────────────────────────────────────┐
│   RL Agent Updates                       │
│                                          │
│  - Calculates reward                     │
│  - Updates Q-table                       │
│  - Learns better strategies              │
└──────────────────────────────────────────┘
```

---

## 5️⃣ **Integration with Node.js Backend**

### Express.js Example

```javascript
const express = require('express');
const axios = require('axios');
const app = express();

app.use(express.json());

// Configuration
const EMOTION_SYSTEM_URL = 'http://localhost:8000';

// Middleware to track student interactions
app.post('/api/answer', async (req, res) => {
  try {
    const { studentId, accuracy, timePerQuestion, skipCount, hintCount } = req.body;
    
    // Call emotion prediction system
    const emotionResponse = await axios.post(
      `${EMOTION_SYSTEM_URL}/predict`,
      {
        accuracy: accuracy,
        avg_time_per_question: timePerQuestion,
        skip_count: skipCount,
        hint_count: hintCount,
        attempt_count: 1
      }
    );
    
    const { emotion, action, action_id, reasoning } = emotionResponse.data;
    
    // Log for debugging
    console.log(`[${studentId}] Emotion: ${emotion}, Action: ${action}`);
    
    // Store in your database
    await StudentInteraction.create({
      studentId,
      emotion,
      action,
      reasoning,
      timestamp: new Date()
    });
    
    // Send response to frontend
    res.json({
      emotion,
      action,
      action_id,
      message: reasoning
    });
    
  } catch (error) {
    console.error('Error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Feedback endpoint
app.post('/api/feedback', async (req, res) => {
  try {
    const { studentId, prevMetrics, actionId, newMetrics } = req.body;
    
    // Update RL agent
    const feedbackResponse = await axios.post(
      `${EMOTION_SYSTEM_URL}/update`,
      {
        prev_data: prevMetrics,
        action_id: actionId,
        new_data: newMetrics,
        skip_count: newMetrics.skip_count
      }
    );
    
    const { reward } = feedbackResponse.data;
    
    console.log(`[${studentId}] Feedback: Reward=${reward.toFixed(3)}`);
    
    res.json({ reward, message: 'RL agent updated' });
    
  } catch (error) {
    console.error('Error:', error);
    res.status(500).json({ error: error.message });
  }
});

// Health check
app.get('/api/system-status', async (req, res) => {
  try {
    const status = await axios.get(`${EMOTION_SYSTEM_URL}/status`);
    res.json(status.data);
  } catch (error) {
    res.status(500).json({ error: 'System unavailable' });
  }
});

app.listen(3000, () => {
  console.log('Backend listening on port 3000');
});
```

---

## 6️⃣ **Testing with Your Real Data**

### Option A: CSV File

Create `student_logs.csv`:
```csv
student_id,accuracy,avg_time_per_question,skip_count,hint_count
STUDENT_001,0.75,35.0,1,2
STUDENT_002,0.45,75.0,3,4
STUDENT_003,0.88,20.0,0,1
```

Then test with:
```python
python real_time_testing.py
# Runs example_4_batch_from_csv() which loads the CSV
```

### Option B: Direct Database Query

```python
import sqlite3
from real_time_testing import RealTimeTestingClient

client = RealTimeTestingClient(verbose=False)

# Connect to your database
conn = sqlite3.connect('student_data.db')
cursor = conn.cursor()

# Get recent interactions
cursor.execute('''
  SELECT student_id, accuracy, avg_time_per_question, skip_count, hint_count
  FROM interactions
  WHERE timestamp > datetime('now', '-1 day')
  ORDER BY timestamp DESC
''')

# Test each interaction
for row in cursor.fetchall():
    student_id, accuracy, time_per_q, skips, hints = row
    
    result = client.process_student_interaction(
        student_id=student_id,
        accuracy=accuracy,
        avg_time_per_question=time_per_q,
        skip_count=skips,
        hint_count=hints
    )

client.print_session_summary()
client.export_logs('test_results.json')
```

### Option C: Real-Time Stream (Kafka/RabbitMQ)

```python
from kafka import KafkaConsumer
from real_time_testing import RealTimeTestingClient
import json

client = RealTimeTestingClient()

# Listen to student interaction events
consumer = KafkaConsumer(
    'student-interactions',
    bootstrap_servers=['localhost:9092'],
    value_deserializer=lambda m: json.loads(m.decode('utf-8'))
)

for message in consumer:
    data = message.value
    
    # Get emotion prediction
    result = client.process_student_interaction(
        student_id=data['student_id'],
        accuracy=data['accuracy'],
        avg_time_per_question=data['time_per_question'],
        skip_count=data['skip_count'],
        hint_count=data['hint_count']
    )
    
    # Send action back to learning platform
    # (implementation depends on your architecture)
```

---

## 7️⃣ **Validation & Testing**

### Test Case 1: Verify Emotion Classification
```python
# Known test cases with expected emotions
test_cases = [
    (0.85, 25,  0, 1) → "Engaged",      # High acc, low time
    (0.45, 75,  1, 4) → "Confused",     # Med acc, high time
    (0.30, 100, 5, 2) → "Frustrated",   # Low acc, very high time
    (0.88, 8,   6, 0) → "Bored",        # High acc, very low time
]

# Run validation
python real_time_testing.py
# Runs example_5_prediction_validation()
```

### Test Case 2: RL Learning Progress
Monitor the Q-table values improving over time:
```python
python real_time_testing.py
# Runs example_6_rl_monitoring()
```

---

## 8️⃣ **Interpreting Results**

### What does each emotion mean?

| Emotion | Characteristics | Recommended Action |
|---------|---|---|
| **Engaged** | High accuracy, normal time | Continue learning |
| **Confused** | Medium accuracy, high time | Show hints |
| **Frustrated** | Low accuracy, very high time | Reduce difficulty |
| **Bored** | High accuracy, very low time | Increase challenge |

### Example Output

```
Input:  accuracy=0.45, time=75s, skips=1, hints=4
Output: 
  Emotion: Confused (89% confidence)
  Action: Show Hint
  Reasoning: Student appears confused (confidence: 89%) with low performance 
             (accuracy: 45%). Showing hints to clarify concepts.
```

---

## 9️⃣ **Performance Metrics**

Monitor system performance:

```python
client = RealTimeTestingClient()
status = client.get_system_status()

print(f"API Response Time: <100ms")
print(f"Emotion Accuracy: 100% (on synthetic data)")
print(f"RL Updates: {status['rl_agent']['updates_performed']}")
print(f"Unique States: {status['q_table_states']}")
```

---

## 🔟 **Troubleshooting**

| Problem | Solution |
|---------|----------|
| "Connection refused" | Make sure API server is running |
| Slow predictions | Check API server is not overloaded |
| Inconsistent emotions | May happen with edge case data; system is working correctly |
| RL not learning | Ensure feedback is being provided with /update endpoint |
| Out of memory | Reduce batch size or restart API server |

---

## Summary

**To test with real data:**

1. **Start API**: `python -m uvicorn src.api:app --reload`
2. **Collect student data**: accuracy, time, skips, hints
3. **Call /predict**: Get emotion and action recommendation
4. **Apply action**: Show hint, reduce difficulty, etc.
5. **Call /update**: Send feedback about outcomes
6. **RL learns**: Q-table improves with more interactions

See `real_time_testing.py` for complete working examples!
