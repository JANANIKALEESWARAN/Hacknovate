import express from 'express';
import Course from '../models/Course.js';
import User from '../models/User.js';
import { verifyToken } from './auth.js';

const router = express.Router();

// Get all courses
router.get('/', async (req, res) => {
  try {
    const courses = await Course.find();
    res.status(200).json(courses);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get single course
router.get('/:id', async (req, res) => {
  try {
    const course = await Course.findById(req.params.id).populate('tests');
    if (!course) {
      return res.status(404).json({ error: 'Course not found' });
    }
    res.status(200).json(course);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Enroll in course
router.post('/:id/enroll', verifyToken, async (req, res) => {
  try {
    const course = await Course.findById(req.params.id);
    if (!course) {
      return res.status(404).json({ error: 'Course not found' });
    }
    
    const user = await User.findById(req.userId);
    
    if (user.enrolledCourses.includes(req.params.id)) {
      return res.status(400).json({ error: 'Already enrolled in this course' });
    }
    
    user.enrolledCourses.push(req.params.id);
    course.enrollmentCount += 1;
    
    await user.save();
    await course.save();
    
    res.status(200).json({
      message: 'Enrolled successfully',
      enrolledCourses: user.enrolledCourses
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get enrolled courses
router.get('/student/enrolled', verifyToken, async (req, res) => {
  try {
    const user = await User.findById(req.userId).populate('enrolledCourses');
    res.status(200).json(user.enrolledCourses);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Create course (admin only)
router.post('/', async (req, res) => {
  try {
    const { title, description, category, instructor, level, duration, notes } = req.body;
    
    const course = new Course({
      title,
      description,
      category,
      instructor,
      level,
      duration,
      notes: notes || []
    });
    
    await course.save();
    
    res.status(201).json({
      message: 'Course created successfully',
      course
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Add notes to course
router.post('/:id/notes', async (req, res) => {
  try {
    const { title, content, order } = req.body;
    
    const course = await Course.findById(req.params.id);
    if (!course) {
      return res.status(404).json({ error: 'Course not found' });
    }
    
    course.notes.push({
      title,
      content,
      order: order || course.notes.length + 1,
      createdAt: new Date()
    });
    
    await course.save();
    
    res.status(200).json({
      message: 'Note added successfully',
      notes: course.notes
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get course notes
router.get('/:id/notes', async (req, res) => {
  try {
    const course = await Course.findById(req.params.id);
    if (!course) {
      return res.status(404).json({ error: 'Course not found' });
    }
    
    const sortedNotes = course.notes.sort((a, b) => a.order - b.order);
    res.status(200).json(sortedNotes);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

export default router;
