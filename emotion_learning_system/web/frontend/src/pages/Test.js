import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios';
import Navbar from '../components/Navbar';

const Test = () => {
  const { testId } = useParams();
  const [test, setTest] = useState(null);
  const [testAttemptId, setTestAttemptId] = useState(null);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(true);
  const [testStarted, setTestStarted] = useState(false);
  const [testSubmitted, setTestSubmitted] = useState(false);
  const [results, setResults] = useState(null);
  const [emotion, setEmotion] = useState(null);

  useEffect(() => {
    fetchTest();
  }, [testId]);

  const fetchTest = async () => {
    try {
      const response = await axios.get(`http://localhost:5000/api/tests/${testId}`);
      setTest(response.data);
    } catch (error) {
      console.error('Error fetching test:', error);
    } finally {
      setLoading(false);
    }
  };

  const startTest = async () => {
    try {
      const response = await axios.post(
        `http://localhost:5000/api/tests/${testId}/start`
      );
      setTestAttemptId(response.data.testAttemptId);
      setTestStarted(true);
      setTest(response.data.test);
    } catch (error) {
      console.error('Error starting test:', error);
      alert('Failed to start test');
    }
  };

  const handleAnswerSelect = (questionId, selectedOption) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: selectedOption
    }));
  };

  const submitAnswer = async () => {
    const currentQuestion = test.questions[currentQuestionIndex];
    const selectedOption = answers[currentQuestion._id];

    if (!selectedOption) {
      alert('Please select an answer');
      return;
    }

    try {
      const response = await axios.post(
        `http://localhost:5000/api/tests/${testAttemptId}/answer`,
        {
          questionId: currentQuestion._id,
          selectedOption,
          timeSpent: 30,
          skipped: false
        }
      );

      setEmotion({
        emotion: response.data.emotion,
        action: response.data.action,
        confidence: response.data.confidence
      });

      if (currentQuestionIndex < test.questions.length - 1) {
        setTimeout(() => {
          setCurrentQuestionIndex(currentQuestionIndex + 1);
          setEmotion(null);
        }, 2000);
      } else {
        submitTest();
      }
    } catch (error) {
      console.error('Error submitting answer:', error);
      alert('Error submitting answer');
    }
  };

  const submitTest = async () => {
    try {
      const response = await axios.post(
        `http://localhost:5000/api/tests/${testAttemptId}/submit`
      );
      setResults(response.data.result);
      setTestSubmitted(true);
    } catch (error) {
      console.error('Error submitting test:', error);
      alert('Error submitting test');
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

  if (!test) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="flex items-center justify-center py-12">
          <p className="text-gray-600">Test not found</p>
        </div>
      </div>
    );
  }

  if (!testStarted) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-2xl mx-auto px-4 py-8">
          <div className="card">
            <h1 className="text-3xl font-bold mb-4">{test.title}</h1>
            <p className="text-gray-700 mb-6">{test.description}</p>

            <div className="bg-blue-50 p-6 rounded-lg mb-6 space-y-3">
              <p className="font-semibold">📋 Test Details:</p>
              <p className="text-sm"><span className="font-semibold">Duration:</span> {test.duration} minutes</p>
              <p className="text-sm"><span className="font-semibold">Questions:</span> {test.totalQuestions}</p>
              <p className="text-sm"><span className="font-semibold">Passing Score:</span> {test.passingScore}%</p>
            </div>

            <div className="bg-indigo-50 p-6 rounded-lg mb-6">
              <p className="text-indigo-900">
                <span className="font-semibold">🎯 Emotion Detection:</span> During the test, our AI will monitor your emotional state and provide adaptive feedback. Answer honestly and don't rush!
              </p>
            </div>

            <button
              onClick={startTest}
              className="btn btn-primary w-full"
            >
              Start Test 🚀
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (testSubmitted && results) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <div className="max-w-2xl mx-auto px-4 py-8">
          <div className="card text-center">
            <div className={`text-6xl mb-4 ${results.passed ? '🎉' : '📝'}`}></div>
            <h1 className="text-3xl font-bold mb-2">
              {results.passed ? 'Congratulations!' : 'Test Completed'}
            </h1>
            
            <div className="text-5xl font-bold text-indigo-600 my-6">
              {results.score}%
            </div>

            <div className="bg-gray-100 p-6 rounded-lg mb-6 space-y-3">
              <p className="text-sm"><span className="font-semibold">Correct Answers:</span> {results.correctAnswers}/{results.totalQuestions}</p>
              <p className="text-sm"><span className="font-semibold">Status:</span> {results.passed ? '✅ PASSED' : '❌ FAILED'}</p>
              <p className="text-sm"><span className="font-semibold">Emotion Detected:</span> {results.primaryEmotion}</p>
              <p className="text-sm"><span className="font-semibold">Reward Earned:</span> ⭐ {results.reward} points</p>
            </div>

            <button
              onClick={() => window.history.back()}
              className="btn btn-primary"
            >
              Back to Course
            </button>
          </div>
        </div>
      </div>
    );
  }

  const currentQuestion = test.questions[currentQuestionIndex];
  const progress = ((currentQuestionIndex + 1) / test.questions.length) * 100;

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      
      <div className="max-w-4xl mx-auto px-4 py-8">
        {/* Progress Bar */}
        <div className="mb-8">
          <div className="flex justify-between mb-2">
            <span className="font-semibold">Question {currentQuestionIndex + 1} of {test.questions.length}</span>
            <span className="text-gray-600">{Math.round(progress)}%</span>
          </div>
          <div className="progress-bar h-2">
            <div
              className="progress-fill"
              style={{ width: `${progress}%` }}
            ></div>
          </div>
        </div>

        {/* Question Card */}
        <div className="card mb-8">
          <h2 className="text-2xl font-bold mb-6">{currentQuestion.question}</h2>

          <div className="space-y-3 mb-8">
            {currentQuestion.options.map((option, index) => (
              <label key={index} className="flex items-center p-4 border-2 border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50 transition"
                style={{
                  borderColor: answers[currentQuestion._id] === option ? '#6366f1' : '#e5e7eb',
                  backgroundColor: answers[currentQuestion._id] === option ? '#eef2ff' : 'white'
                }}
              >
                <input
                  type="radio"
                  name="answer"
                  value={option}
                  checked={answers[currentQuestion._id] === option}
                  onChange={() => handleAnswerSelect(currentQuestion._id, option)}
                  className="w-4 h-4 cursor-pointer"
                />
                <span className="ml-3 font-semibold">{option}</span>
              </label>
            ))}
          </div>

          {emotion && (
            <div className={`p-4 rounded-lg mb-6 ${
              emotion.emotion === 'Engaged' ? 'bg-green-50' :
              emotion.emotion === 'Confused' ? 'bg-yellow-50' :
              emotion.emotion === 'Frustrated' ? 'bg-red-50' :
              'bg-blue-50'
            }`}>
              <p className="font-semibold mb-2">
                🤖 Emotion Detected: <span className={`emotion-badge emotion-${emotion.emotion.toLowerCase()}`}>{emotion.emotion}</span>
              </p>
              <p className="text-sm">
                <span className="font-semibold">Suggested Action:</span> {emotion.action}
              </p>
            </div>
          )}

          <button
            onClick={submitAnswer}
            disabled={!answers[currentQuestion._id]}
            className="btn btn-primary w-full"
          >
            {currentQuestionIndex === test.questions.length - 1 ? 'Submit Test' : 'Next Question'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default Test;
