import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Eye, EyeOff, Maximize2, Info } from 'lucide-react';
import './HeatmapViewer.css';

const HeatmapViewer = ({ images }) => {
  const [activeView, setActiveView] = useState('overlay');
  const [showOriginal, setShowOriginal] = useState(true);
  const [fullscreen, setFullscreen] = useState(false);

  const views = [
    { id: 'original', label: 'Original', image: images.original },
    { id: 'heatmap', label: 'Grad-CAM', image: images.gradcam_heatmap },
    { id: 'overlay', label: 'Overlay', image: images.gradcam_overlay },
    { id: 'lime', label: 'LIME', image: images.lime_boundary },
  ];

  return (
    <div className="heatmap-viewer">
      <div className="viewer-header">
        <div className="viewer-title">
          <h3>Explainability Heatmaps</h3>
          <span className="badge badge-info">
            <Info size={14} />
            Visual Explanations
          </span>
        </div>
        
        <div className="viewer-controls">
          <button
            className={`view-toggle ${!showOriginal ? 'active' : ''}`}
            onClick={() => setShowOriginal(!showOriginal)}
          >
            {showOriginal ? <Eye size={18} /> : <EyeOff size={18} />}
            {showOriginal ? 'Hide' : 'Show'} Original
          </button>
          <button
            className="fullscreen-toggle"
            onClick={() => setFullscreen(!fullscreen)}
          >
            <Maximize2 size={18} />
          </button>
        </div>
      </div>

      <div className="view-tabs">
        {views.map((view) => (
          <motion.button
            key={view.id}
            className={`view-tab ${activeView === view.id ? 'active' : ''}`}
            onClick={() => setActiveView(view.id)}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            {view.label}
          </motion.button>
        ))}
      </div>

      <div className={`viewer-content ${fullscreen ? 'fullscreen' : ''}`}>
        {showOriginal && activeView !== 'original' && (
          <motion.div
            className="image-panel"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
          >
            <div className="panel-label">Original X-Ray</div>
            <div className="image-wrapper">
              <img src={images.original} alt="Original" />
            </div>
          </motion.div>
        )}

        <motion.div
          className="image-panel main-panel"
          key={activeView}
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.3 }}
        >
          <div className="panel-label">
            {views.find(v => v.id === activeView)?.label}
          </div>
          <div className="image-wrapper main-image">
            <img 
              src={views.find(v => v.id === activeView)?.image} 
              alt={activeView}
            />
            {activeView === 'heatmap' && (
              <div className="heatmap-legend">
                <div className="legend-title">Attention Intensity</div>
                <div className="legend-gradient"></div>
                <div className="legend-labels">
                  <span>Low</span>
                  <span>High</span>
                </div>
              </div>
            )}
          </div>
        </motion.div>
      </div>

      <div className="viewer-info">
        {activeView === 'overlay' && (
          <div className="info-card">
            <h4>Grad-CAM Overlay</h4>
            <p>Red/yellow regions indicate areas the model focused on when making its prediction. Higher intensity indicates stronger attention.</p>
          </div>
        )}
        {activeView === 'heatmap' && (
          <div className="info-card">
            <h4>Gradient-weighted Class Activation Mapping</h4>
            <p>Visualizes which regions of the image were most important for the classification decision using gradient information.</p>
          </div>
        )}
        {activeView === 'lime' && (
          <div className="info-card">
            <h4>LIME Explanation</h4>
            <p>Shows local interpretable features. Highlighted segments contributed most significantly to the model's prediction.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default HeatmapViewer;