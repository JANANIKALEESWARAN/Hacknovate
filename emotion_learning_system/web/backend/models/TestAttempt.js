import mongoose from 'mongoose';

const testAttemptSchema = new mongoose.Schema({
  studentId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  testId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Test',
    required: true
  },
  courseId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Course',
    required: true
  },
  startTime: {
    type: Date,
    default: Date.now
  },
  endTime: {
    type: Date,
    default: null
  },
  answers: [{
    questionId: mongoose.Schema.Types.ObjectId,
    selectedOption: String,
    isCorrect: Boolean,
    timeSpent: Number,
    skipped: Boolean,
    emotionAtQuestion: String
  }],
  score: {
    type: Number,
    default: 0
  },
  totalQuestions: {
    type: Number,
    required: true
  },
  correctAnswers: {
    type: Number,
    default: 0
  },
  accuracy: {
    type: Number,
    default: 0
  },
  status: {
    type: String,
    enum: ['In Progress', 'Completed', 'Abandoned'],
    default: 'In Progress'
  },
  primaryEmotion: {
    type: String,
    enum: ['Engaged', 'Confused', 'Frustrated', 'Bored'],
    default: null
  },
  emotionChanges: [{
    emotion: String,
    timestamp: Date,
    confidence: Number
  }],
  adaptiveActions: [{
    action: String,
    timestamp: Date,
    reward: Number
  }],
  finalReward: {
    type: Number,
    default: 0
  },
  passed: {
    type: Boolean,
    default: false
  }
});

export default mongoose.model('TestAttempt', testAttemptSchema);
