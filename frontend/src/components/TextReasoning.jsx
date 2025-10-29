import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { FileText, AlertTriangle, Lightbulb, CheckCircle2, ChevronDown, ChevronUp, Copy, Download } from 'lucide-react';
import { toast } from 'react-toastify';
import './TextReasoning.css';

const TextReasoning = ({ report }) => {
  const [expandedSections, setExpandedSections] = useState({
    summary: true,
    findings: true,
    impression: true,
    recommendations: true,
    confidence: true
  });

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const copyReport = () => {
    const reportText = `
RADIOLOGY REPORT
================

SUMMARY:
${report.summary}

VISUAL DESCRIPTION:
${report.visual_description}

FINDINGS:
${report.findings.map((f, i) => `${i + 1}. ${f}`).join('\n')}

IMPRESSION:
${report.impression}

RECOMMENDATIONS:
${report.recommendations.map((r, i) => `${i + 1}. ${r}`).join('\n')}

CONFIDENCE ASSESSMENT:
Level: ${report.confidence_assessment.level}
Score: ${report.confidence_assessment.score.toFixed(1)}%
${report.confidence_assessment.reliability}
    `.trim();

    navigator.clipboard.writeText(reportText);
    toast.success('Report copied to clipboard!');
  };

  const downloadReport = () => {
    const reportText = `
RADIOLOGY REPORT
Generated: ${new Date().toLocaleString()}
================

SUMMARY:
${report.summary}

VISUAL DESCRIPTION:
${report.visual_description}

FINDINGS:
${report.findings.map((f, i) => `${i + 1}. ${f}`).join('\n')}

IMPRESSION:
${report.impression}

RECOMMENDATIONS:
${report.recommendations.map((r, i) => `${i + 1}. ${r}`).join('\n')}

CONFIDENCE ASSESSMENT:
Level: ${report.confidence_assessment.level}
Score: ${report.confidence_assessment.score.toFixed(1)}%
${report.confidence_assessment.reliability}
    `.trim();

    const blob = new Blob([reportText], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `radiology-report-${Date.now()}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    toast.success('Report downloaded!');
  };

  const Section = ({ title, icon: Icon, content, sectionKey, badge }) => (
    <motion.div
      className="report-section"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
    >
      <div className="section-header" onClick={() => toggleSection(sectionKey)}>
        <div className="section-title-wrapper">
          <Icon size={20} className="section-icon" />
          <h4>{title}</h4>
          {badge && <span className={`badge ${badge.class}`}>{badge.text}</span>}
        </div>
        <motion.button
          className="expand-button"
          animate={{ rotate: expandedSections[sectionKey] ? 180 : 0 }}
        >
          <ChevronDown size={20} />
        </motion.button>
      </div>

      <AnimatePresence>
        {expandedSections[sectionKey] && (
          <motion.div
            className="section-content"
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3 }}
          >
            {content}
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );

  return (
    <div className="text-reasoning">
      <div className="reasoning-header">
        <div className="header-left">
          <FileText size={28} className="main-icon" />
          <div>
            <h3>Detailed Medical Report</h3>
            <p className="subtitle">AI-Generated Diagnostic Report</p>
          </div>
        </div>
        <div className="header-actions">
          <button className="btn btn-secondary" onClick={copyReport}>
            <Copy size={18} />
            Copy
          </button>
          <button className="btn btn-primary" onClick={downloadReport}>
            <Download size={18} />
            Download
          </button>
        </div>
      </div>

      <div className="sections-container">
        <Section
          title="Summary"
          icon={FileText}
          sectionKey="summary"
          content={
            <p className="section-text">{report.summary}</p>
          }
        />

        <Section
          title="Visual Description"
          icon={AlertTriangle}
          sectionKey="description"
          content={
            <p className="section-text highlighted">{report.visual_description}</p>
          }
        />

        <Section
          title="Clinical Findings"
          icon={CheckCircle2}
          sectionKey="findings"
          content={
            <ul className="findings-list">
              {report.findings.map((finding, index) => (
                <motion.li
                  key={index}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                >
                  {finding}
                </motion.li>
              ))}
            </ul>
          }
        />

        <Section
          title="Impression"
          icon={Lightbulb}
          sectionKey="impression"
          content={
            <div className="impression-box">
              <p className="section-text">{report.impression}</p>
            </div>
          }
        />

        <Section
          title="Recommendations"
          icon={AlertTriangle}
          sectionKey="recommendations"
          content={
            <ol className="recommendations-list">
                            {report.recommendations.map((rec, index) => (
                <motion.li
                  key={index}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                >
                  {rec}
                </motion.li>
              ))}
            </ol>
          }
        />

        <Section
          title="Confidence Assessment"
          icon={CheckCircle2}
          sectionKey="confidence"
          badge={{
            class: report.confidence_assessment.level === 'Very High' || report.confidence_assessment.level === 'High' 
              ? 'badge-success' 
              : report.confidence_assessment.level === 'Moderate' 
              ? 'badge-warning' 
              : 'badge-danger',
            text: report.confidence_assessment.level
          }}
          content={
            <div className="confidence-content">
              <div className="confidence-score">
                <span className="score-label">Confidence Score:</span>
                <span className="score-value">{report.confidence_assessment.score.toFixed(1)}%</span>
              </div>
              <div className="confidence-bar-full">
                <motion.div
                  className="confidence-fill"
                  initial={{ width: 0 }}
                  animate={{ width: `${report.confidence_assessment.score}%` }}
                  transition={{ duration: 1, ease: "easeOut" }}
                />
              </div>
              <p className="reliability-text">{report.confidence_assessment.reliability}</p>
            </div>
          }
        />
      </div>

      <div className="disclaimer">
        <AlertTriangle size={18} />
        <p>
          <strong>Disclaimer:</strong> This report is generated by an AI system and should be used as a 
          supplementary tool only. All diagnoses must be verified by qualified medical professionals. 
          Clinical correlation is essential.
        </p>
      </div>
    </div>
  );
};

export default TextReasoning;