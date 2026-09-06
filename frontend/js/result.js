/**
 * CrashGuard AI - Results Dashboard Controller
 * Handles animated SVG gauge, risk vector visualization, and dispatch reports.
 */

let lastPredictionData = null;

const GAUGE_CIRCUMFERENCE = 565.487; // 2 * PI * 90

function showLoadingState() {
  document.getElementById('empty-state').style.display = 'none';
  document.getElementById('active-results').style.display = 'none';
  document.getElementById('loading-state').style.display = 'block';
}

function hideLoadingState() {
  document.getElementById('loading-state').style.display = 'none';
}

function clearResults() {
  lastPredictionData = null;
  document.getElementById('loading-state').style.display = 'none';
  document.getElementById('active-results').style.display = 'none';
  document.getElementById('empty-state').style.display = 'block';
}

function displayPredictionResult(data) {
  lastPredictionData = data;
  hideLoadingState();
  document.getElementById('empty-state').style.display = 'none';
  const resultsContainer = document.getElementById('active-results');
  resultsContainer.style.display = 'block';

  const {
    severity,
    severity_level,
    badge,
    color,
    confidence,
    confidence_percent,
    explanation,
    contributing_factors = [],
    risk_breakdown = {},
    recommendations = []
  } = data;

  // 1. Radial Gauge Animation
  const gaugeCircle = document.getElementById('gauge-circle');
  const gaugeConfidence = document.getElementById('gauge-confidence');
  
  const clampedConfidence = Math.min(Math.max(confidence, 0.05), 1.0);
  const offset = GAUGE_CIRCUMFERENCE * (1 - clampedConfidence);
  
  gaugeCircle.style.stroke = color || '#06b6d4';
  gaugeCircle.style.strokeDashoffset = offset;
  gaugeConfidence.textContent = `${Math.round(confidence_percent || confidence * 100)}%`;

  // 2. Severity Banner
  const sevBanner = document.getElementById('severity-banner');
  sevBanner.className = `severity-banner sev-${severity_level}`;
  
  const sevTitle = document.getElementById('sev-badge-title');
  const sevDesc = document.getElementById('sev-badge-desc');
  sevTitle.textContent = badge || `Level ${severity_level} - ${severity}`;
  sevDesc.textContent = explanation || '';

  // 3. Risk Vectors Breakdown
  const weatherScore = Math.round(risk_breakdown.weather_hazard || 20);
  const infraScore = Math.round(risk_breakdown.infrastructure_hazard || 20);
  const tempScore = Math.round(risk_breakdown.temporal_hazard || 20);

  document.getElementById('score-weather').textContent = `${weatherScore}%`;
  document.getElementById('bar-weather').style.width = `${weatherScore}%`;

  document.getElementById('score-infra').textContent = `${infraScore}%`;
  document.getElementById('bar-infra').style.width = `${infraScore}%`;

  document.getElementById('score-temporal').textContent = `${tempScore}%`;
  document.getElementById('bar-temporal').style.width = `${tempScore}%`;

  // 4. Contributing Factors List
  const factorsList = document.getElementById('factors-list');
  factorsList.innerHTML = '';
  if (contributing_factors && contributing_factors.length > 0) {
    contributing_factors.forEach(factor => {
      const li = document.createElement('li');
      li.textContent = factor;
      factorsList.appendChild(li);
    });
  } else {
    const li = document.createElement('li');
    li.textContent = 'Baseline conditions with no major single hazard spike.';
    factorsList.appendChild(li);
  }

  // 5. Recommendations List
  const recsList = document.getElementById('recommendations-list');
  recsList.innerHTML = '';
  if (recommendations && recommendations.length > 0) {
    recommendations.forEach(rec => {
      const li = document.createElement('li');
      li.textContent = rec;
      recsList.appendChild(li);
    });
  } else {
    const li = document.createElement('li');
    li.textContent = 'Standard municipal traffic protocol applies.';
    recsList.appendChild(li);
  }

  // Scroll into view on mobile
  if (window.innerWidth <= 1024) {
    resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

/**
 * Copy formatted incident brief to clipboard
 */
function copyIncidentBrief() {
  if (!lastPredictionData) return;

  const data = lastPredictionData;
  const timestamp = new Date().toUTCString();
  
  const briefText = `
========================================
CRASHGUARD AI - INCIDENT SEVERITY BRIEF
========================================
Timestamp: ${timestamp}
Severity:  ${data.badge} (${data.severity})
Certainty: ${Math.round(data.confidence_percent || data.confidence * 100)}%
Hazard Index: ${data.risk_breakdown?.composite_hazard_index || 'N/A'}/100

ENVIRONMENTAL BREAKDOWN:
- Weather Vulnerability:   ${data.risk_breakdown?.weather_hazard || 'N/A'}%
- Infrastructure Hazard:   ${data.risk_breakdown?.infrastructure_hazard || 'N/A'}%
- Temporal Congestion:     ${data.risk_breakdown?.temporal_hazard || 'N/A'}%

PRIMARY RISK DRIVERS:
${data.contributing_factors?.map(f => `• ${f}`).join('\n') || 'None'}

EMERGENCY PROTOCOLS & DISPATCH:
${data.recommendations?.map(r => `• ${r}`).join('\n') || 'None'}
========================================
Generated by CrashGuard AI Platform
`.trim();

  navigator.clipboard.writeText(briefText).then(() => {
    const copyBtnText = document.getElementById('copy-brief-text');
    const original = copyBtnText.textContent;
    copyBtnText.textContent = 'Copied to Clipboard! ✓';
    setTimeout(() => {
      copyBtnText.textContent = original;
    }, 2500);
  }).catch(err => {
    console.error('Clipboard copy failed:', err);
    alert('Failed to copy to clipboard. Please copy manually.');
  });
}

// Attach export listeners
document.addEventListener('DOMContentLoaded', () => {
  const copyBtn = document.getElementById('btn-copy-brief');
  if (copyBtn) copyBtn.addEventListener('click', copyIncidentBrief);

  const printBtn = document.getElementById('btn-print-report');
  if (printBtn) printBtn.addEventListener('click', () => window.print());
});
