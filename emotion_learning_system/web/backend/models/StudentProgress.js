import mongoose from 'mongoose';

const studentProgressSchema = new mongoose.Schema({
  studentId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true,
    unique: true
  },
  totalCoursesEnrolled: {
    type: Number,
    default: 0
  },
  coursesCompleted: {
    type: Number,
    default: 0
  },
  totalTestsTaken: {
    type: Number,
    default: 0
  },
  testsPassed: {
    type: Number,
    default: 0
  },
  averageScore: {
    type: Number,
    default: 0
  },
  emotionStats: {
    engaged: { type: Number, default: 0 },
    confused: { type: Number, default: 0 },
    frustrated: { type: Number, default: 0 },
    bored: { type: Number, default: 0 }
  },
  mostFrequentEmotion: {
    type: String,
    enum: ['Engaged', 'Confused', 'Frustrated', 'Bored'],
    default: 'Engaged'
  },
  totalRewardEarned: {
    type: Number,
    default: 0
  },
  learningStreak: {
    type: Number,
    default: 0
  },
  lastActive: {
    type: Date,
    default: Date.now
  },
  courseProgress: [{
    courseId: mongoose.Schema.Types.ObjectId,
    enrolledDate: Date,
    notesViewed: [String],
    testAttempts: [mongoose.Schema.Types.ObjectId],
    currentScore: Number,
    status: String
  }],
  updatedAt: {
    type: Date,
    default: Date.now
  }
});

export default mongoose.model('StudentProgress', studentProgressSchema);
