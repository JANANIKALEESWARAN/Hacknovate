import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import axios from 'axios';
import Navbar from '../components/Navbar';

const CourseDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [course, setCourse] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    fetchCourse();
  }, [id]);

  const fetchCourse = async () => {
    try {
      const response = await axios.get(`http://localhost:5000/api/courses/${id}`);
      setCourse(response.data);
    } catch (error) {
      console.error('Error fetching course:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex items-center justify-center py-12">
          <div className="inline-block animate-spin text-indigo-600">⏳</div>
        </div>
      </div>
    );
  }

  if (!course) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex items-center justify-center py-12">
          <p className="text-gray-600">Course not found</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Course Header */}
        <div className="card gradient-primary text-white mb-8">
          <h1 className="text-4xl font-bold mb-2">{course.title}</h1>
          <p className="text-lg mb-4">{course.description}</p>
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6">
            <div>
              <p className="text-sm opacity-90">Instructor</p>
              <p className="font-bold">{course.instructor}</p>
            </div>
            <div>
              <p className="text-sm opacity-90">Level</p>
              <p className="font-bold">{course.level}</p>
            </div>
            <div>
              <p className="text-sm opacity-90">Duration</p>
              <p className="font-bold">{course.duration}</p>
            </div>
            <div>
              <p className="text-sm opacity-90">Students</p>
              <p className="font-bold">{course.enrollmentCount}</p>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="mb-8 flex gap-4 border-b border-gray-300">
          <button
            onClick={() => setActiveTab('overview')}
            className={`px-6 py-3 font-semibold border-b-2 transition ${
              activeTab === 'overview'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-600 hover:text-gray-900'
            }`}
          >
            Overview
          </button>
          <button
            onClick={() => setActiveTab('notes')}
            className={`px-6 py-3 font-semibold border-b-2 transition ${
              activeTab === 'notes'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-600 hover:text-gray-900'
            }`}
          >
            📖 Notes ({course.notes?.length || 0})
          </button>
          <button
            onClick={() => setActiveTab('tests')}
            className={`px-6 py-3 font-semibold border-b-2 transition ${
              activeTab === 'tests'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-gray-600 hover:text-gray-900'
            }`}
          >
            🧪 Tests ({course.tests?.length || 0})
          </button>
        </div>

        {/* Tab Content */}
        <div>
          {activeTab === 'overview' && (
            <div className="card">
              <h2 className="text-2xl font-bold mb-4">Course Overview</h2>
              <p className="text-gray-700 mb-6">{course.description}</p>
              
              <div className="bg-indigo-50 p-6 rounded-lg mb-6">
                <p className="text-indigo-900">
                  <span className="font-semibold">💡 Emotion-Aware Learning:</span> This course uses AI to detect your emotional state during learning and provides personalized adaptive feedback based on your emotions. If you're struggling, we'll adjust the difficulty and offer more hints!
                </p>
              </div>

              <button
                onClick={() => setActiveTab('notes')}
                className="btn btn-primary"
              >
                Start Learning 📖
              </button>
            </div>
          )}

          {activeTab === 'notes' && (
            <div>
              {course.notes && course.notes.length > 0 ? (
                <div className="space-y-4">
                  {course.notes
                    .sort((a, b) => a.order - b.order)
                    .map((note, index) => (
                      <div key={index} className="card">
                        <div className="flex items-start gap-4">
                          <div className="flex-shrink-0 w-10 h-10 bg-indigo-100 text-indigo-600 rounded-full flex items-center justify-center font-bold">
                            {index + 1}
                          </div>
                          <div className="flex-1">
                            <h3 className="text-xl font-bold mb-2">{note.title}</h3>
                            <p className="text-gray-700 whitespace-pre-line">{note.content}</p>
                          </div>
                        </div>
                      </div>
                    ))}
                </div>
              ) : (
                <div className="card text-center text-gray-600">
                  <p>No notes available yet</p>
                </div>
              )}
            </div>
          )}

          {activeTab === 'tests' && (
            <div>
              {course.tests && course.tests.length > 0 ? (
                <div className="space-y-4">
                  {course.tests.map((test) => (
                    <div key={test._id} className="card">
                      <div className="flex items-center justify-between">
                        <div>
                          <h3 className="text-xl font-bold">{test.title}</h3>
                          <p className="text-gray-600 mt-1">{test.description}</p>
                          <div className="flex gap-4 mt-3 text-sm text-gray-600">
                            <span>⏱️ {test.duration} mins</span>
                            <span>❓ {test.totalQuestions} questions</span>
                            <span>✅ Pass: {test.passingScore}%</span>
                          </div>
                        </div>
                        <button
                          onClick={() => navigate(`/tests/${test._id}`)}
                          className="btn btn-primary"
                        >
                          Take Test 🧪
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="card text-center text-gray-600">
                  <p>No tests available yet</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default CourseDetail;
