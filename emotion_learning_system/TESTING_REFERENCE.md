## Quick Testing Reference Card

### 🚀 Start Here (2 minutes)

```bash
# Terminal 1: Start API Server
python -m uvicorn src.api:app --reload

# Terminal 2: Run Real-Time Tests
python real_time_testing.py
```

---

### 📊 Real-Time Testing Examples

#### 1. Test Single Student
```python
from real_time_testing import RealTimeTestingClient

client = RealTimeTestingClient()

result = client.process_student_interaction(
    student_id="STUDENT_001",
    accuracy=0.75,
    avg_time_per_question=35,
    skip_count=1,
    hint_count=2
)

print(f"Emotion: {result['emotion']}")
print(f"Action: {result['action']}")
```

#### 2. Test with Feedback Loop
```python
# Get prediction
prediction = client.process_student_interaction(
    student_id="STU_001",
    accuracy=0.50,
    avg_time_per_question=60,
    skip_count=2,
    hint_count=2
)

# [Student uses recommended action...]

# Provide feedback
feedback = client.provide_feedback(
    student_id="STU_001",
    prev_interaction={'accuracy': 0.50, 'avg_time_per_question': 60, ...},
    action_taken=prediction['action_id'],
    new_interaction={'accuracy': 0.65, 'avg_time_per_question': 45, ...}
)

print(f"Reward: {feedback['reward']}")
```

#### 3. Test Multiple Students
```python
students = [
    {"id": "STU_001", "accuracy": 0.85, "time": 25, "skips": 0, "hints": 1},
    {"id": "STU_002", "accuracy": 0.45, "time": 75, "skips": 2, "hints": 4},
    {"id": "STU_003", "accuracy": 0.30, "time": 100, "skips": 5, "hints": 2},
]

for stu in students:
    result = client.process_student_interaction(
        student_id=stu['id'],
        accuracy=stu['accuracy'],
        avg_time_per_question=stu['time'],
        skip_count=stu['skips'],
        hint_count=stu['hints']
    )
    print(f"{stu['id']}: {result['emotion']}")
```

---

### 📡 API Endpoints

#### POST /predict
Get emotion and teaching action
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"accuracy": 0.75, "avg_time_per_question": 35, "skip_count": 1, "hint_count": 2, "attempt_count": 2}'
```

**Response:**
```json
{
  "emotion": "Engaged",
  "emotion_probabilities": {"Engaged": 0.92, "Confused": 0.05, ...},
  "action": "Continue Normal Learning",
  "action_id": 3,
  "performance_level": "High",
  "reasoning": "Student appears engaged..."
}
```

#### POST /update
Provide feedback for RL learning
```bash
curl -X POST "http://localhost:8000/update" \
  -H "Content-Type: application/json" \
  -d '{
    "prev_data": {"accuracy": 0.50, "avg_time_per_question": 60, ...},
    "action_id": 0,
    "new_data": {"accuracy": 0.65, "avg_time_per_question": 45, ...},
    "skip_count": 1
  }'
```

**Response:**
```json
{
  "reward": 1.25,
  "q_table_sample": {...},
  "message": "RL agent updated with reward=1.250"
}
```

#### GET /status
Check system health
```bash
curl "http://localhost:8000/status"
```

**Response:**
```json
{
  "status": "ready",
  "emotion_classifier": {"status": "trained", "model_type": "randomforest"},
  "rl_agent": {
    "episodes_completed": 200,
    "updates_performed": 2145,
    "current_epsilon": "0.0250",
    "avg_episode_reward": 0.542
  }
}
```

---

### 🎯 Data Format Required

```python
{
    "accuracy": 0.0-1.0,              # Classification accuracy
    "avg_time_per_question": 0.0+,    # Time in seconds
    "skip_count": 0+,                 # Integer count
    "hint_count": 0+,                 # Integer count
    "attempt_count": 1+ (optional)    # Integer count
}
```

---

### 📈 Expected Emotions & Actions

**Emotions:**
- 0: Engaged → Continue normal learning
- 1: Confused → Show hint
- 2: Frustrated → Reduce difficulty
- 3: Bored → Increase challenge

**Actions:**
- 0: Show Hint
- 1: Reduce Difficulty
- 2: Encourage / Motivation
- 3: Continue Normal Learning

---

### ⚙️ Configuration

#### Change API Port
```bash
python -m uvicorn src.api:app --port 8001
```

#### Enable/Disable Verbose Logging
```python
client = RealTimeTestingClient(verbose=True)   # See details
client = RealTimeTestingClient(verbose=False)  # Silent
```

---

### 📝 Common Patterns

#### Pattern 1: Session with Learning
```python
interactions = [
    {"accuracy": 0.40, "avg_time_per_question": 90, ...},  # Initial
    {"accuracy": 0.55, "avg_time_per_question": 70, ...},  # After hint
    {"accuracy": 0.70, "avg_time_per_question": 50, ...},  # Improved
    {"accuracy": 0.85, "avg_time_per_question": 30, ...},  # Final
]

for prev, curr in zip(interactions[:-1], interactions[1:]):
    pred = client.process_student_interaction("STU_001", **prev)
    feedback = client.provide_feedback("STU_001", prev, pred['action_id'], curr)
```

#### Pattern 2: Batch Testing
```python
import pandas as pd

df = pd.read_csv('student_logs.csv')

for _, row in df.iterrows():
    result = client.process_student_interaction(
        student_id=row['student_id'],
        accuracy=row['accuracy'],
        avg_time_per_question=row['avg_time_per_question'],
        skip_count=row['skip_count'],
        hint_count=row['hint_count']
    )
```

#### Pattern 3: Export Results
```python
client.print_session_summary()
client.export_logs("testing_results.json")
```

---

### ✅ Validation Checklist

- [ ] API server is running (port 8000)
- [ ] Can get `/health` response
- [ ] Can POST to `/predict` with valid data
- [ ] Emotions are in range [Engaged, Confused, Frustrated, Bored]
- [ ] Actions are in range [Show Hint, Reduce Difficulty, Encourage, Continue]
- [ ] Rewards are numeric values
- [ ] Q-table updates after `/update` calls

---

### 🐛 Debugging Tips

```python
# Check API health
status = client.get_system_status()
print(status)

# Enable verbose output
client = RealTimeTestingClient(verbose=True)

# View prediction details
result = client.process_student_interaction(...)
print(json.dumps(result, indent=2))

# Check logs
client.export_logs("debug_logs.json")
```

---

### 📚 Learn More

- See `REAL_TIME_TESTING.md` for detailed guide
- See `README.md` for full system documentation
- See `real_time_testing.py` for complete examples
- See `example_client.py` for API usage patterns

---

**Ready to test?** Run: `python real_time_testing.py`
