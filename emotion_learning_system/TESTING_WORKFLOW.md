# Complete Real-Time Testing Workflow

## Overview

This guide walks you through testing the Emotion-Aware Adaptive Learning System with real student data, from setup to validation.

---

## 🎯 Quick Start (5 Minutes)

### Step 1: Terminal 1 - Start API Server
```bash
cd d:\AIML\emotion_learning_system
python -m uvicorn src.api:app --reload
```

**Expected output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Step 2: Terminal 2 - Run Real-Time Tests
```bash
cd d:\AIML\emotion_learning_system
python real_time_testing.py
```

**This runs 6 examples automatically**

---

## 📋 Testing Workflow

### Phase 1: Validation (Check System Works)

#### Test 1.1: API Health Check
```python
from real_time_testing import RealTimeTestingClient

client = RealTimeTestingClient()

# Should print: ✓ API Server is running
if client.check_api_health():
    print("✓ System is ready for testing")
```

#### Test 1.2: Single Prediction
```python
result = client.process_student_interaction(
    student_id="TEST_001",
    accuracy=0.75,
    avg_time_per_question=35,
    skip_count=1,
    hint_count=2
)

# Should return valid emotion and action
assert result['emotion'] in ['Engaged', 'Confused', 'Frustrated', 'Bored']
assert result['action_id'] in [0, 1, 2, 3]
print("✓ Prediction working correctly")
```

### Phase 2: Integration (Test with Real Data)

#### Test 2.1: Load Real Student Data
```python
import pandas as pd

# Load your real student interaction data
df = pd.read_csv('student_logs.csv')  # Required columns:
# - student_id
# - accuracy
# - avg_time_per_question
# - skip_count
# - hint_count

print(f"Loaded {len(df)} student interactions")

# Validate data format
assert all(0 <= df['accuracy'] <= 1)
assert all(df['skip_count'] >= 0)
print("✓ Data validation passed")
```

#### Test 2.2: Batch Process Real Data
```python
client = RealTimeTestingClient(verbose=False)

for idx, row in df.iterrows():
    result = client.process_student_interaction(
        student_id=row['student_id'],
        accuracy=row['accuracy'],
        avg_time_per_question=row['avg_time_per_question'],
        skip_count=row['skip_count'],
        hint_count=row['hint_count']
    )
    
    if (idx + 1) % 10 == 0:
        print(f"Processed {idx+1}/{len(df)} records")

print("✓ Batch processing complete")
```

### Phase 3: Feedback Loop (Test Learning)

#### Test 3.1: Single Feedback Cycle
```python
# Get initial prediction
prev_data = {
    "accuracy": 0.50,
    "avg_time_per_question": 60,
    "skip_count": 2,
    "hint_count": 1,
    "attempt_count": 1
}

pred = client.process_student_interaction("STU_001", **prev_data)
action_id = pred['action_id']

# Simulate student response to action
new_data = {
    "accuracy": 0.65,  # Improved!
    "avg_time_per_question": 45,
    "skip_count": 1,
    "hint_count": 2,
    "attempt_count": 2
}

# Provide feedback
feedback = client.provide_feedback(
    student_id="STU_001",
    prev_interaction=prev_data,
    action_taken=action_id,
    new_interaction=new_data
)

print(f"Reward: {feedback['reward']:.3f}")
# Positive reward = good action choice
assert feedback['reward'] > 0, "Hint was helpful"
print("✓ Feedback learning working")
```

#### Test 3.2: Multi-Step Learning Session
```python
# Simulate a 4-step learning session

session_data = [
    # Step 1: Confused
    {"accuracy": 0.40, "avg_time_per_question": 90, "skip_count": 3, "hint_count": 1},
    # Step 2: After hint
    {"accuracy": 0.55, "avg_time_per_question": 70, "skip_count": 2, "hint_count": 3},
    # Step 3: After encouragement
    {"accuracy": 0.70, "avg_time_per_question": 50, "skip_count": 1, "hint_count": 2},
    # Step 4: Final
    {"accuracy": 0.85, "avg_time_per_question": 30, "skip_count": 0, "hint_count": 1},
]

prev_pred = None

for i, data in enumerate(session_data):
    print(f"\n[Step {i+1}] Student interaction")
    
    # Get prediction
    pred = client.process_student_interaction("STU_001", **data)
    print(f"  Emotion: {pred['emotion']}")
    print(f"  Action: {pred['action']}")
    
    # Provide feedback about previous action
    if prev_pred is not None and i > 0:
        feedback = client.provide_feedback(
            student_id="STU_001",
            prev_interaction=session_data[i-1],
            action_taken=prev_pred['action_id'],
            new_interaction=data
        )
        print(f"  Reward: {feedback['reward']:.3f}")
    
    prev_pred = pred

print("\n✓ Learning session complete - system learned from feedback")
```

### Phase 4: Validation (Check Accuracy)

#### Test 4.1: Known Test Cases
```python
# Test with known ground truth

test_cases = [
    {
        'data': {
            'accuracy': 0.85,
            'avg_time_per_question': 25,
            'skip_count': 0,
            'hint_count': 1,
            'attempt_count': 1
        },
        'expected_emotion': 'Engaged'
    },
    {
        'data': {
            'accuracy': 0.45,
            'avg_time_per_question': 75,
            'skip_count': 1,
            'hint_count': 4,
            'attempt_count': 3
        },
        'expected_emotion': 'Confused'
    },
    # ... more test cases
]

correct = 0

for test in test_cases:
    result = client.process_student_interaction(
        "TEST",
        **test['data']
    )
    
    if result['emotion'] == test['expected_emotion']:
        correct += 1

accuracy = (correct / len(test_cases)) * 100
print(f"Validation Accuracy: {accuracy:.1f}%")
assert accuracy >= 80, "Model should have reasonable accuracy"
```

#### Test 4.2: Edge Cases
```python
# Test boundary conditions

edge_cases = [
    # Perfect student
    {"accuracy": 1.0, "avg_time_per_question": 10, "skip_count": 0, "hint_count": 0},
    # Struggling student
    {"accuracy": 0.0, "avg_time_per_question": 999, "skip_count": 100, "hint_count": 1},
    # Zero values
    {"accuracy": 0.0, "avg_time_per_question": 0, "skip_count": 0, "hint_count": 0},
    # Missing optional field
    {"accuracy": 0.5, "avg_time_per_question": 50, "skip_count": 2, "hint_count": 1},
]

for case in edge_cases:
    try:
        result = client.process_student_interaction("TEST", **case)
        assert result is not None
        print(f"✓ Edge case handled: {result['emotion']}")
    except Exception as e:
        print(f"✗ Edge case failed: {e}")
```

### Phase 5: Monitoring (Track Learning Progress)

#### Test 5.1: Check RL Agent Progress
```python
import time

print("Monitoring RL agent learning...")
print(f"{'Time':<10} {'Episodes':<12} {'Updates':<12} {'Epsilon':<10}")
print("─" * 45)

for i in range(6):
    status = client.get_system_status()
    rl = status['rl_agent']
    
    print(f"{i*10}s       {rl['episodes_completed']:<12} "
          f"{rl['updates_performed']:<12} {rl['current_epsilon']:<10}")
    
    if i < 5:
        time.sleep(10)
```

#### Test 5.2: Q-Table Sample
```python
status = client.get_system_status()

print(f"Q-Table Statistics:")
print(f"  Total States: {status['q_table_states']}")
print(f"  Episodes: {status['rl_agent']['episodes_completed']}")
print(f"  Average Reward: {status['rl_agent']['avg_episode_reward']}")
```

### Phase 6: Export & Analysis

#### Test 6.1: Export Results
```python
# Export testing logs
client.export_logs('test_results.json')

# Export summary
client.print_session_summary()

# Save for analysis
import json

with open('test_results.json') as f:
    results = json.load(f)

print(f"Total predictions: {results['total_predictions']}")
print(f"Total feedback updates: {results['total_feedback']}")
```

#### Test 6.2: Analyze Results
```python
import json
import pandas as pd

# Load results
with open('test_results.json') as f:
    results = json.load(f)

# Create DataFrame
predictions = pd.DataFrame(results['predictions'])

# Analyze emotions
emotion_counts = predictions.output.apply(lambda x: x['emotion']).value_counts()
print("\nEmotion Distribution:")
print(emotion_counts)

# Analyze actions
actions = predictions.output.apply(lambda x: x['action']).value_counts()
print("\nAction Distribution:")
print(actions)

# Analyze rewards
feedback_data = pd.DataFrame(results['feedback'])
if len(feedback_data) > 0:
    print(f"\nReward Statistics:")
    print(f"  Mean: {feedback_data['reward'].mean():.3f}")
    print(f"  Std: {feedback_data['reward'].std():.3f}")
    print(f"  Min: {feedback_data['reward'].min():.3f}")
    print(f"  Max: {feedback_data['reward'].max():.3f}")
```

---

## 📊 Expected Results

### Emotion Classification
- Should correctly classify emotions for different student patterns
- Engaged: accuracy > 0.75, time < 40s
- Confused: accuracy 0.4-0.6, time > 60s
- Frustrated: accuracy < 0.35, time > 80s
- Bored: accuracy > 0.8, time < 15s, high skips

### Action Selection
- Engaged → Continue Normal Learning
- Confused → Show Hint / Encourage
- Frustrated → Reduce Difficulty / Encourage
- Bored → Continue / Increase Challenge

### Reward Function
- Positive reward: accuracy improves, confusion reduces
- Negative reward: accuracy drops, skips increase
- Average reward should be near zero over time

---

## ✅ Checklist

- [ ] API server running on port 8000
- [ ] Health check passing
- [ ] Single predictions working
- [ ] Batch processing works
- [ ] Feedback loop operational
- [ ] RL agent updating Q-table
- [ ] Test accuracy > 80%
- [ ] Edge cases handled
- [ ] Results exported to JSON
- [ ] Performance acceptable (<100ms per prediction)

---

## 🚀 Next Steps

1. **Collect Real Data**: Gather actual student interaction logs
2. **Test Integration**: Connect to your Node.js backend
3. **Monitor Performance**: Track system metrics over time
4. **Fine-Tune Rewards**: Adjust reward function if needed
5. **Validate Results**: Compare predictions with manual annotations

---

## 📞 Support

For issues, check:
- `REAL_TIME_TESTING.md` - Detailed guide
- `TESTING_REFERENCE.md` - Quick reference
- `README.md` - Full documentation
- `real_time_testing.py` - Working code examples
