import React from 'react';
import { motion } from 'framer-motion';
import { Brain, Activity, Info, Github, ExternalLink } from 'lucide-react';
import './Sidebar.css';

const Sidebar = () => {
  return (
    <motion.aside
      className="sidebar"
      initial={{ x: -300 }}
      animate={{ x: 0 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
    >
      <div className="sidebar-header">
        <div className="logo">
          <Brain size={32} className="logo-icon" />
          <div className="logo-text">
            <h1>XAI Radiology</h1>
            <span>Explainable AI Dashboard</span>
          </div>
        </div>
      </div>

      <div className="sidebar-content">
        <div className="info-section">
          <h3 className="section-title">
            <Activity size={18} />
            About This Tool
          </h3>
          <p className="section-text">
            Advanced AI-powered radiology analysis combining state-of-the-art deep learning 
            with explainable AI techniques to provide transparent diagnostic insights.
          </p>
        </div>

        <div className="info-section">
          <h3 className="section-title">
            <Info size={18} />
            Features
          </h3>
          <ul className="features-list">
            <li>
              <span className="feature-icon">🔍</span>
              <div>
                <strong>Grad-CAM Visualization</strong>
                <p>See exactly where the AI is focusing</p>
              </div>
            </li>
            <li>
              <span className="feature-icon">🎯</span>
              <div>
                <strong>LIME Explanations</strong>
                <p>Understand local feature importance</p>
              </div>
            </li>
            <li>
              <span className="feature-icon">📊</span>
              <div>
                <strong>Multi-Class Classification</strong>
                <p>Detect various conditions with confidence scores</p>
              </div>
            </li>
            <li>
              <span className="feature-icon">📝</span>
              <div>
                <strong>Natural Language Reports</strong>
                <p>AI-generated medical reports in plain language</p>
              </div>
            </li>
          </ul>
        </div>

        <div className="info-section">
          <h3 className="section-title">Technologies</h3>
          <div className="tech-badges">
            <span className="tech-badge">PyTorch</span>
            <span className="tech-badge">Vision Transformers</span>
            <span className="tech-badge">BLIP</span>
            <span className="tech-badge">FastAPI</span>
            <span className="tech-badge">React</span>
            <span className="tech-badge">Framer Motion</span>
          </div>
        </div>
      </div>

      <div className="sidebar-footer">
        <a 
          href="https://github.com" 
          target="_blank" 
          rel="noopener noreferrer"
          className="footer-link"
        >
          <Github size={18} />
          View on GitHub
          <ExternalLink size={14} />
        </a>
        <p className="copyright">© 2024 XAI Radiology Dashboard</p>
      </div>
    </motion.aside>
  );
};

export default Sidebar;