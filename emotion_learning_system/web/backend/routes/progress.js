import express from 'express';
import StudentProgress from '../models/StudentProgress.js';
import TestAttempt from '../models/TestAttempt.js';
import { verifyToken } from './auth.js';

const router = express.Router();

// Get student progress
router.get('/', verifyToken, async (req, res) => {
  try {
    let progress = await StudentProgress.findOne({ studentId: req.userId })
      .populate('courseProgress.courseId');
    
    if (!progress) {
      progress = new StudentProgress({ studentId: req.userId });
      await progress.save();
    }
    
    res.status(200).json(progress);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get course progress
router.get('/course/:courseId', verifyToken, async (req, res) => {
  try {
    const testAttempts = await TestAttempt.find({
      studentId: req.userId,
      courseId: req.params.courseId
    }).sort({ endTime: -1 });
    
    const stats = {
      totalAttempts: testAttempts.length,
      passedAttempts: testAttempts.filter(t => t.passed).length,
      averageScore: testAttempts.length > 0
        ? testAttempts.reduce((sum, t) => sum + t.score, 0) / testAttempts.length
        : 0,
      recentAttempts: testAttempts.slice(0, 5),
      totalRewardEarned: testAttempts.reduce((sum, t) => sum + t.finalReward, 0)
    };
    
    res.status(200).json(stats);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get learning analytics
router.get('/analytics/dashboard', verifyToken, async (req, res) => {
  try {
    const progress = await StudentProgress.findOne({ studentId: req.userId });
    const testAttempts = await TestAttempt.find({ studentId: req.userId });
    
    const analytics = {
      overview: {
        coursesEnrolled: progress?.totalCoursesEnrolled || 0,
        testsTaken: progress?.totalTestsTaken || 0,
        testsPassed: progress?.testsPassed || 0,
        averageScore: Math.round(progress?.averageScore || 0),
        totalReward: Math.round(progress?.totalRewardEarned || 0)
      },
      emotionBreakdown: progress?.emotionStats || {
        engaged: 0,
        confused: 0,
        frustrated: 0,
        bored: 0
      },
      mostFrequentEmotion: progress?.mostFrequentEmotion || 'Engaged',
      recentTests: testAttempts.slice(0, 10).map(t => ({
        id: t._id,
        score: Math.round(t.score),
        passed: t.passed,
        emotion: t.primaryEmotion,
        reward: t.finalReward,
        date: t.endTime
      })),
      learningStreak: progress?.learningStreak || 0
    };
    
    res.status(200).json(analytics);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
