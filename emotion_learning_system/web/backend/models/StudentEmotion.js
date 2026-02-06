import mongoose from 'mongoose';

const studentEmotionSchema = new mongoose.Schema({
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
  testAttemptId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'TestAttempt',
    required: true
  },
  emotion: {
    type: String,
    enum: ['Engaged', 'Confused', 'Frustrated', 'Bored'],
    required: true
  },
  confidence: {
    type: Number,
    min: 0,
    max: 1,
    required: true
  },
  featureData: {
    accuracy: Number,
    avgTimePerQuestion: Number,
    skipCount: Number,
    hintCount: Number
  },
  recommendedAction: {
    type: String,
    enum: ['Show Hint', 'Reduce Difficulty', 'Encourage', 'Increase Challenge'],
    default: 'Encourage'
  },
  performanceLevel: {
    type: String,
    enum: ['Very Low', 'Low', 'Medium', 'High', 'Very High'],
    required: true
  },
  timestamp: {
    type: Date,
    default: Date.now
  }
});

export default mongoose.model('StudentEmotion', studentEmotionSchema);
