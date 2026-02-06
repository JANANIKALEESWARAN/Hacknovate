import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import Navbar from '../components/Navbar';

const Courses = () => {
  const [courses, setCourses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('All');
  const navigate = useNavigate();

  useEffect(() => {
    fetchCourses();
  }, []);

  const fetchCourses = async () => {
    try {
      const response = await axios.get('http://localhost:5000/api/courses');
      setCourses(response.data);
    } catch (error) {
      console.error('Error fetching courses:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleEnroll = async (courseId) => {
    try {
      await axios.post(`http://localhost:5000/api/courses/${courseId}/enroll`);
      alert('Enrolled successfully!');
      navigate(`/courses/${courseId}`);
    } catch (error) {
      alert(error.response?.data?.error || 'Enrollment failed');
    }
  };

  const filteredCourses = filter === 'All' 
    ? courses 
    : courses.filter(c => c.category === filter);

  const categories = ['All', ...new Set(courses.map(c => c.category))];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-slate-100 to-slate-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-6 py-12">
        <div className="mb-12">
          <h1 className="text-5xl font-black bg-gradient-to-r from-indigo-600 to-pink-600 bg-clip-text text-transparent mb-3">
            Explore Courses 📚
          </h1>
          <p className="text-xl text-slate-600 font-medium">Choose a course and start learning with emotion-aware feedback</p>
        </div>

        {/* Filter */}
        <div className="mb-10 flex gap-3 flex-wrap">
          {categories.map(cat => (
            <button
              key={cat}
              onClick={() => setFilter(cat)}
              className={`px-6 py-2.5 rounded-lg font-semibold transition-all duration-300 ${
                filter === cat
                  ? 'gradient-primary text-white shadow-lg shadow-indigo-500/30'
                  : 'bg-white text-slate-700 border border-slate-300 hover:shadow-md hover:border-indigo-400'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        {loading ? (
          <div className="flex flex-col items-center justify-center py-20">
            <div className="animate-spin text-5xl mb-4">⏳</div>
            <p className="text-lg text-slate-600 font-medium">Loading courses...</p>
          </div>
        ) : filteredCourses.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {filteredCourses.map(course => (
              <div key={course._id} className="card group">
                <div className="mb-4">
                  <div className="text-4xl mb-3">📖</div>
                  <h3 className="text-2xl font-bold text-slate-900 mb-2 group-hover:text-indigo-600 transition-colors">{course.title}</h3>
                  <p className="text-slate-600 line-clamp-2">{course.description}</p>
                </div>
                
                <div className="space-y-3 mb-8 pb-6 border-b border-slate-200">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold text-slate-700">👨‍🏫 Instructor</span>
                    <span className="text-sm text-slate-600">{course.instructor}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold text-slate-700">📈 Level</span>
                    <span className="text-sm font-bold text-indigo-600">{course.level}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold text-slate-700">⏱️ Duration</span>
                    <span className="text-sm text-slate-600">{course.duration}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold text-slate-700">👥 Students</span>
                    <span className="text-sm font-bold text-pink-600">{course.enrollmentCount}</span>
                  </div>
                </div>

                <div className="space-y-2">
                  <button
                    onClick={() => navigate(`/courses/${course._id}`)}
                    className="btn btn-outline w-full"
                  >
                    View Details
                  </button>
                  <button
                    onClick={() => handleEnroll(course._id)}
                    className="btn btn-primary w-full"
                  >
                    Enroll Now
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="card text-center py-16">
            <p className="text-2xl mb-4">📚</p>
            <p className="text-lg text-slate-600 mb-6">No courses found in this category</p>
            <button 
              onClick={() => setFilter('All')}
              className="btn btn-primary"
            >
              View All Courses
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default Courses;
