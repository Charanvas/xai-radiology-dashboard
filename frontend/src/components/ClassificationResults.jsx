import React from 'react';
import { motion } from 'framer-motion';
import { Activity, AlertCircle, CheckCircle, TrendingUp } from 'lucide-react';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';
import './ClassificationResults.css';

const ClassificationResults = ({ classification }) => {
  const { predictions, primary_diagnosis, confidence } = classification;

  const getConfidenceColor = (conf) => {
    if (conf >= 85) return 'var(--success)';
    if (conf >= 70) return 'var(--warning)';
    return 'var(--danger)';
  };

  const getConfidenceBadge = (conf) => {
    if (conf >= 85) return { class: 'badge-success', icon: CheckCircle, text: 'High Confidence' };
    if (conf >= 70) return { class: 'badge-warning', icon: AlertCircle, text: 'Moderate Confidence' };
    return { class: 'badge-danger', icon: AlertCircle, text: 'Low Confidence' };
  };

  const badge = getConfidenceBadge(confidence);
  const BadgeIcon = badge.icon;

  // Prepare chart data
  const pieData = predictions.map((pred, index) => ({
    name: pred.condition,
    value: pred.probability * 100,
    color: `hsl(${210 + index * 30}, 70%, 50%)`
  }));

  const barData = predictions.map(pred => ({
    condition: pred.condition,
    confidence: pred.confidence
  }));

  return (
    <div className="classification-results">
      {/* Primary Diagnosis Card */}
      <motion.div
        className="diagnosis-card primary-card"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
      >
        <div className="card-header">
          <div className="header-content">
            <Activity size={24} className="header-icon" />
            <div>
              <h3>Primary Diagnosis</h3>
              <p className="subtitle">AI-Powered Analysis</p>
            </div>
          </div>
          <span className={`badge ${badge.class}`}>
            <BadgeIcon size={14} />
            {badge.text}
          </span>
        </div>

        <div className="diagnosis-content">
          <div className="diagnosis-name">{primary_diagnosis}</div>
          <div className="confidence-display">
            <div className="confidence-bar-container">
              <motion.div
                className="confidence-bar"
                initial={{ width: 0 }}
                animate={{ width: `${confidence}%` }}
                transition={{ duration: 1, ease: "easeOut" }}
                style={{ background: getConfidenceColor(confidence) }}
              />
            </div>
            <span className="confidence-value" style={{ color: getConfidenceColor(confidence) }}>
              {confidence.toFixed(1)}%
            </span>
          </div>
        </div>
      </motion.div>

      {/* Charts Section */}
      <div className="charts-container">
        {/* Pie Chart */}
        <motion.div
          className="chart-card"
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.2 }}
        >
          <h4 className="chart-title">Probability Distribution</h4>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value.toFixed(1)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
                animationBegin={0}
                animationDuration={800}
              >
                {pieData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border-color)',
                  borderRadius: '8px',
                  color: 'var(--text-primary)'
                }}
              />
            </PieChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Bar Chart */}
        <motion.div
          className="chart-card"
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
        >
          <h4 className="chart-title">Confidence Levels</h4>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={barData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border-color)" />
              <XAxis 
                dataKey="condition" 
                tick={{ fill: 'var(--text-secondary)', fontSize: 12 }}
                angle={-45}
                textAnchor="end"
                height={80}
              />
              <YAxis 
                tick={{ fill: 'var(--text-secondary)' }}
                label={{ value: 'Confidence (%)', angle: -90, position: 'insideLeft', fill: 'var(--text-secondary)' }}
              />
              <Tooltip
                contentStyle={{
                  background: 'var(--bg-secondary)',
                  border: '1px solid var(--border-color)',
                  borderRadius: '8px',
                  color: 'var(--text-primary)'
                }}
              />
              <Bar dataKey="confidence" fill="var(--primary)" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </motion.div>
      </div>

      {/* Detailed Predictions List */}
      <motion.div
        className="predictions-list"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
      >
        <h4 className="list-title">
          <TrendingUp size={20} />
          Detailed Predictions
        </h4>
        <div className="predictions-grid">
          {predictions.map((pred, index) => (
            <motion.div
              key={index}
              className="prediction-item"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.5 + index * 0.1 }}
            >
              <div className="prediction-header">
                <span className="prediction-rank">#{index + 1}</span>
                <span className="prediction-name">{pred.condition}</span>
              </div>
              <div className="prediction-bar-wrapper">
                <motion.div
                  className="prediction-bar"
                  initial={{ width: 0 }}
                  animate={{ width: `${pred.confidence}%` }}
                  transition={{ duration: 0.8, delay: 0.5 + index * 0.1 }}
                  style={{
                    background: index === 0 ? 'var(--primary)' : 'var(--gray)'
                  }}
                />
              </div>
              <span className="prediction-value">{pred.confidence.toFixed(2)}%</span>
            </motion.div>
          ))}
        </div>
      </motion.div>
    </div>
  );
};

export default ClassificationResults;