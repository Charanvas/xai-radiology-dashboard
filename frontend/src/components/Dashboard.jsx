import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { toast, ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

import Sidebar from './Sidebar';
import FileUpload from './FileUpload';
import LoadingAnimation from './LoadingAnimation';
import HeatmapViewer from './HeatmapViewer';
import ClassificationResults from './ClassificationResults';
import TextReasoning from './TextReasoning';
import { analyzeXray } from '../utils/api';

import './Dashboard.css';

const Dashboard = () => {
  const [file, setFile] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleFileSelect = async (selectedFile) => {
    setFile(selectedFile);
    setError(null);
    setResults(null);
    
    // Start analysis
    await handleAnalyze(selectedFile);
  };

  const handleAnalyze = async (fileToAnalyze) => {
    setAnalyzing(true);
    setProgress(0);

    // Simulate progress
    const progressInterval = setInterval(() => {
      setProgress(prev => {
        if (prev >= 90) {
          clearInterval(progressInterval);
          return 90;
        }
        return prev + 10;
      });
    }, 500);

    try {
      const response = await analyzeXray(fileToAnalyze, (uploadProgress) => {
        setProgress(Math.min(uploadProgress, 95));
      });

      clearInterval(progressInterval);
      setProgress(100);

      setTimeout(() => {
        setResults(response);
        setAnalyzing(false);
        setProgress(0);
        toast.success('Analysis completed successfully!');
      }, 500);

    } catch (err) {
      clearInterval(progressInterval);
      setAnalyzing(false);
      setProgress(0);
      setError(err.response?.data?.detail || 'Analysis failed. Please try again.');
      toast.error('Analysis failed. Please try again.');
      console.error('Analysis error:', err);
    }
  };

  return (
    <div className="dashboard">
      <Sidebar />
      
      <main className="main-content">
        <div className="content-wrapper">
          <motion.header
            className="dashboard-header"
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <div>
              <h2 className="dashboard-title">Medical Imaging Analysis</h2>
              <p className="dashboard-subtitle">
                Upload an X-ray image for comprehensive AI-powered analysis with explainable insights
              </p>
            </div>
          </motion.header>

          <div className="dashboard-content">
            {!results && !analyzing && (
              <motion.div
                className="upload-section"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
              >
                <FileUpload onFileSelect={handleFileSelect} isAnalyzing={analyzing} />
                
                {error && (
                  <motion.div
                    className="error-message"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                  >
                    <span className="error-icon">⚠️</span>
                    {error}
                  </motion.div>
                )}
              </motion.div>
            )}

            <AnimatePresence>
              {analyzing && (
                <LoadingAnimation 
                  message="Analyzing X-Ray..."
                  progress={progress}
                />
              )}
            </AnimatePresence>

            {results && !analyzing && (
              <motion.div
                className="results-container"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 0.5 }}
              >
                <div className="results-grid">
                  {/* Classification Results */}
                  <motion.div
                    className="result-section"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.1 }}
                  >
                    <ClassificationResults classification={results.classification} />
                  </motion.div>

                  {/* Heatmap Viewer */}
                  <motion.div
                    className="result-section full-width"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.2 }}
                  >
                    <HeatmapViewer images={results.images} />
                  </motion.div>

                  {/* Text Reasoning */}
                  <motion.div
                    className="result-section full-width"
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.3 }}
                  >
                    <TextReasoning report={results.report} />
                  </motion.div>
                </div>

                {/* Action Buttons */}
                <motion.div
                  className="results-actions"
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 }}
                >
                  <button
                    className="btn btn-primary"
                    onClick={() => {
                      setResults(null);
                      setFile(null);
                    }}
                  >
                    Analyze New Image
                  </button>
                </motion.div>
              </motion.div>
            )}
          </div>
        </div>
      </main>

      <ToastContainer
        position="top-right"
        autoClose={3000}
        hideProgressBar={false}
        newestOnTop
        closeOnClick
        rtl={false}
        pauseOnFocusLoss
        draggable
        pauseOnHover
        theme="dark"
      />
    </div>
  );
};

export default Dashboard;