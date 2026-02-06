import express from 'express';
import StudentEmotion from '../models/StudentEmotion.js';
import { verifyToken } from './auth.js';

const router = express.Router();

// Get emotions for a student
router.get('/student/:studentId', verifyToken, async (req, res) => {
  try {
    const emotions = await StudentEmotion.find({ studentId: req.params.studentId })
      .sort({ timestamp: -1 });
    
    res.status(200).json(emotions);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get emotion stats for a course
router.get('/course/:courseId/stats', verifyToken, async (req, res) => {
  try {
    const emotions = await StudentEmotion.find({ 
      courseId: req.params.courseId,
      studentId: req.userId
    });
    
    const stats = {
      engaged: emotions.filter(e => e.emotion === 'Engaged').length,
      confused: emotions.filter(e => e.emotion === 'Confused').length,
      frustrated: emotions.filter(e => e.emotion === 'Frustrated').length,
      bored: emotions.filter(e => e.emotion === 'Bored').length,
      total: emotions.length,
      averageConfidence: emotions.length > 0 
        ? emotions.reduce((sum, e) => sum + e.confidence, 0) / emotions.length 
        : 0
    };
    
    res.status(200).json(stats);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
