import express from 'express';
import Test from '../models/Test.js';
import TestAttempt from '../models/TestAttempt.js';
import Course from '../models/Course.js';
import StudentEmotion from '../models/StudentEmotion.js';
import StudentProgress from '../models/StudentProgress.js';
import { verifyToken } from './auth.js';
import axios from 'axios';

const router = express.Router();

// Get all tests for a course
router.get('/course/:courseId', async (req, res) => {
  try {
    const tests = await Test.find({ courseId: req.params.courseId });
    res.status(200).json(tests);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get single test
router.get('/:id', async (req, res) => {
  try {
    const test = await Test.findById(req.params.id);
    if (!test) {
      return res.status(404).json({ error: 'Test not found' });
    }
    res.status(200).json(test);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Start test attempt
router.post('/:testId/start', verifyToken, async (req, res) => {
  try {
    const test = await Test.findById(req.params.testId);
    if (!test) {
      return res.status(404).json({ error: 'Test not found' });
    }
    
    const testAttempt = new TestAttempt({
      studentId: req.userId,
      testId: req.params.testId,
      courseId: test.courseId,
      totalQuestions: test.totalQuestions,
      startTime: new Date()
    });
    
    await testAttempt.save();
    
    res.status(201).json({
      message: 'Test started',
      testAttemptId: testAttempt._id,
      test: {
        id: test._id,
        title: test.title,
        duration: test.duration,
        totalQuestions: test.totalQuestions,
        questions: test.questions.map(q => ({
          _id: q._id,
          question: q.question,
          options: q.options,
          difficulty: q.difficulty
        }))
      }
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Submit answer and detect emotion
router.post('/:testAttemptId/answer', verifyToken, async (req, res) => {
  try {
    const { questionId, selectedOption, timeSpent, skipped } = req.body;
    
    const testAttempt = await TestAttempt.findById(req.params.testAttemptId);
    if (!testAttempt) {
      return res.status(404).json({ error: 'Test attempt not found' });
    }
    
    const test = await Test.findById(testAttempt.testId);
    const question = test.questions.id(questionId);
    
    if (!question) {
      return res.status(404).json({ error: 'Question not found' });
    }
    
    const isCorrect = selectedOption === question.correctAnswer;
    
    // Add answer to test attempt
    testAttempt.answers.push({
      questionId,
      selectedOption,
      isCorrect,
      timeSpent: timeSpent || 0,
      skipped: skipped || false
    });
    
    if (isCorrect) {
      testAttempt.correctAnswers += 1;
    }
    
    // Calculate accuracy after each question
    testAttempt.accuracy = (testAttempt.correctAnswers / testAttempt.answers.length) * 100;
    
    // Prepare data for emotion detection
    const emotionData = {
      accuracy: testAttempt.accuracy / 100,
      avg_time_per_question: testAttempt.answers.reduce((sum, a) => sum + a.timeSpent, 0) / testAttempt.answers.length,
      skip_count: testAttempt.answers.filter(a => a.skipped).length,
      hint_count: 0 // Would be tracked if hints are provided
    };
    
    let emotionResult = { emotion: 'Engaged', confidence: 0.5, action: 'Encourage', performance: 'Medium' };
    
    // Call Python emotion detection service if available
    try {
      const response = await axios.post(process.env.ML_SERVICE_URL + '/predict', emotionData, {
        timeout: 5000
      });
      emotionResult = {
        emotion: response.data.emotion,
        confidence: response.data.confidence,
        action: response.data.action_name,
        performance: response.data.performance_level
      };
    } catch (mlError) {
      console.log('ML Service unavailable, using default emotion');
    }
    
    // Save emotion record
    const studentEmotion = new StudentEmotion({
      studentId: req.userId,
      testId: testAttempt.testId,
      courseId: testAttempt.courseId,
      testAttemptId: req.params.testAttemptId,
      emotion: emotionResult.emotion,
      confidence: emotionResult.confidence,
      featureData: emotionData,
      recommendedAction: emotionResult.action,
      performanceLevel: emotionResult.performance
    });
    
    await studentEmotion.save();
    testAttempt.answers[testAttempt.answers.length - 1].emotionAtQuestion = emotionResult.emotion;
    
    await testAttempt.save();
    
    res.status(200).json({
      message: 'Answer recorded',
      emotion: emotionResult.emotion,
      confidence: emotionResult.confidence,
      action: emotionResult.action,
      performance: emotionResult.performance,
      currentScore: testAttempt.accuracy,
      progress: `${testAttempt.answers.length}/${testAttempt.totalQuestions}`
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Submit test
router.post('/:testAttemptId/submit', verifyToken, async (req, res) => {
  try {
    const testAttempt = await TestAttempt.findById(req.params.testAttemptId);
    if (!testAttempt) {
      return res.status(404).json({ error: 'Test attempt not found' });
    }
    
    const test = await Test.findById(testAttempt.testId);
    
    // Final calculations
    testAttempt.endTime = new Date();
    testAttempt.score = testAttempt.accuracy;
    testAttempt.passed = testAttempt.accuracy >= test.passingScore;
    testAttempt.status = 'Completed';
    
    // Calculate primary emotion
    const emotionStats = {};
    testAttempt.answers.forEach(a => {
      if (a.emotionAtQuestion) {
        emotionStats[a.emotionAtQuestion] = (emotionStats[a.emotionAtQuestion] || 0) + 1;
      }
    });
    
    testAttempt.primaryEmotion = Object.keys(emotionStats).reduce((a, b) => 
      emotionStats[a] > emotionStats[b] ? a : b, 'Engaged');
    
    // Calculate reward based on performance and emotion
    let reward = 0;
    const accuracyReward = testAttempt.accuracy / 100 * 2;
    const emotionBonus = testAttempt.primaryEmotion === 'Engaged' ? 1 : 0;
    const timeBonus = testAttempt.answers.reduce((sum, a) => sum + (a.timeSpent || 0), 0) < test.duration * 60 * 1000 ? 0.5 : 0;
    
    reward = accuracyReward + emotionBonus + timeBonus;
    testAttempt.finalReward = Math.round(reward * 100) / 100;
    
    await testAttempt.save();
    
    // Update student progress
    let progress = await StudentProgress.findOne({ studentId: req.userId });
    if (!progress) {
      progress = new StudentProgress({ studentId: req.userId });
    }
    
    progress.totalTestsTaken += 1;
    if (testAttempt.passed) progress.testsPassed += 1;
    progress.totalRewardEarned += testAttempt.finalReward;
    progress.averageScore = (progress.averageScore * (progress.totalTestsTaken - 1) + testAttempt.score) / progress.totalTestsTaken;
    progress.lastActive = new Date();
    
    // Update emotion stats
    if (emotionStats[testAttempt.primaryEmotion]) {
      progress.emotionStats[testAttempt.primaryEmotion.toLowerCase()] = 
        (progress.emotionStats[testAttempt.primaryEmotion.toLowerCase()] || 0) + 1;
    }
    
    progress.mostFrequentEmotion = testAttempt.primaryEmotion;
    
    await progress.save();
    
    res.status(200).json({
      message: 'Test submitted successfully',
      result: {
        score: Math.round(testAttempt.score),
        passed: testAttempt.passed,
        primaryEmotion: testAttempt.primaryEmotion,
        reward: testAttempt.finalReward,
        correctAnswers: testAttempt.correctAnswers,
        totalQuestions: testAttempt.totalQuestions
      }
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Create test (admin)
router.post('/', async (req, res) => {
  try {
    const { courseId, title, description, duration, totalQuestions, passingScore, questions } = req.body;
    
    const test = new Test({
      courseId,
      title,
      description,
      duration,
      totalQuestions,
      passingScore,
      questions
    });
    
    await test.save();
    
    // Add test to course
    const course = await Course.findById(courseId);
    if (course) {
      course.tests.push(test._id);
      await course.save();
    }
    
    res.status(201).json({
      message: 'Test created successfully',
      test
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
