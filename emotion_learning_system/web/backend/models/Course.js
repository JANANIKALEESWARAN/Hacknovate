import mongoose from 'mongoose';

const courseSchema = new mongoose.Schema({
  title: {
    type: String,
    required: true,
    trim: true
  },
  description: {
    type: String,
    required: true
  },
  category: {
    type: String,
    required: true,
    enum: ['Mathematics', 'Science', 'English', 'History', 'Programming', 'Other']
  },
  thumbnail: {
    type: String,
    default: null
  },
  instructor: {
    type: String,
    required: true
  },
  level: {
    type: String,
    enum: ['Beginner', 'Intermediate', 'Advanced'],
    default: 'Beginner'
  },
  duration: {
    type: String,
    default: '4 weeks'
  },
  enrollmentCount: {
    type: Number,
    default: 0
  },
  notes: [{
    title: String,
    content: String,
    order: Number,
    createdAt: {
      type: Date,
      default: Date.now
    }
  }],
  tests: [{
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Test'
  }],
  createdAt: {
    type: Date,
    default: Date.now
  },
  updatedAt: {
    type: Date,
    default: Date.now
  }
});

export default mongoose.model('Course', courseSchema);
