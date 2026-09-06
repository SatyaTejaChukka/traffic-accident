/**
 * CrashGuard AI - Interactive Form Controller
 * Synchronizes dual range/number inputs, clock selectors, hazard cards, and real-time hazard meter.
 */

const formElement = document.getElementById('incident-form');

// Mapping of range sliders to number inputs and badges
const sliderConfigs = [
  {
    sliderId: 'temp-slider',
    inputId: 'temperature',
    badgeId: 'temp-badge',
    format: (val) => `${parseFloat(val).toFixed(1)} °F`
  },
  {
    sliderId: 'wind-chill-slider',
    inputId: 'wind-chill',
    badgeId: 'wind-chill-badge',
    format: (val) => `${parseFloat(val).toFixed(1)} °F`
  },
  {
    sliderId: 'vis-slider',
    inputId: 'visibility',
    badgeId: 'vis-badge',
    format: (val) => {
      const v = parseFloat(val);
      let desc = 'Clear';
      if (v < 1.0) desc = 'Dense Fog';
      else if (v < 3.0) desc = 'Restricted';
      else if (v < 6.0) desc = 'Moderate';
      return `${v.toFixed(1)} mi (${desc})`;
    }
  },
  {
    sliderId: 'precip-slider',
    inputId: 'precipitation',
    badgeId: 'precip-badge',
    format: (val) => {
      const p = parseFloat(val);
      let desc = 'Dry';
      if (p > 0.25) desc = 'Heavy Downpour';
      else if (p > 0.08) desc = 'Rain';
      else if (p > 0.0) desc = 'Drizzle';
      return `${p.toFixed(2)} in (${desc})`;
    }
  },
  {
    sliderId: 'wind-speed-slider',
    inputId: 'wind-speed',
    badgeId: 'wind-speed-badge',
    format: (val) => {
      const w = parseFloat(val);
      let desc = 'Calm';
      if (w > 30) desc = 'Gale Force';
      else if (w > 18) desc = 'Strong Breeze';
      else if (w > 8) desc = 'Moderate';
      return `${w.toFixed(1)} mph (${desc})`;
    }
  },
  {
    sliderId: 'humidity-slider',
    inputId: 'humidity',
    badgeId: 'humidity-badge',
    format: (val) => `${parseInt(val, 10)} %`
  },
  {
    sliderId: 'pressure-slider',
    inputId: 'pressure',
    badgeId: 'pressure-badge',
    format: (val) => `${parseFloat(val).toFixed(2)} in`
  }
];

function initSliderSync() {
  sliderConfigs.forEach(({ sliderId, inputId, badgeId, format }) => {
    const slider = document.getElementById(sliderId);
    const input = document.getElementById(inputId);
    const badge = document.getElementById(badgeId);

    if (!slider || !input) return;

    const updateFromSlider = () => {
      input.value = slider.value;
      if (badge && format) badge.textContent = format(slider.value);
      updateLiveRiskMeter();
    };

    const updateFromInput = () => {
      slider.value = input.value;
      if (badge && format) badge.textContent = format(input.value);
      updateLiveRiskMeter();
    };

    slider.addEventListener('input', updateFromSlider);
    input.addEventListener('input', updateFromInput);

    // Initial badge text
    if (badge && format) badge.textContent = format(slider.value);
  });
}

/**
 * 24-Hour Clock Controller
 */
function initTimeClock() {
  const hourSlider = document.getElementById('hour-slider');
  const hourInput = document.getElementById('hour');
  const timeDisplay = document.getElementById('time-display-text');
  const periodBadge = document.getElementById('time-period-badge');

  if (!hourSlider) return;

  const updateTime = () => {
    const hour = parseInt(hourSlider.value, 10);
    hourInput.value = hour;

    const period = hour >= 12 ? 'PM' : 'AM';
    const displayHour = hour % 12 === 0 ? 12 : hour % 12;
    timeDisplay.textContent = `${displayHour}:00 ${period}`;

    if (hour >= 7 && hour <= 9) {
      periodBadge.textContent = '🌅 Morning Peak Rush';
      periodBadge.style.color = '#f59e0b';
      periodBadge.style.background = 'rgba(245, 158, 11, 0.15)';
    } else if (hour >= 16 && hour <= 19) {
      periodBadge.textContent = '🌇 Evening Peak Rush';
      periodBadge.style.color = '#f97316';
      periodBadge.style.background = 'rgba(249, 115, 22, 0.15)';
    } else if (hour >= 22 || hour <= 4) {
      periodBadge.textContent = '🌙 Late Night Fatigue Window';
      periodBadge.style.color = '#ef4444';
      periodBadge.style.background = 'rgba(239, 68, 68, 0.15)';
    } else {
      periodBadge.textContent = '☀️ Regular Traffic Flow';
      periodBadge.style.color = '#38bdf8';
      periodBadge.style.background = 'rgba(14, 165, 233, 0.15)';
    }

    updateLiveRiskMeter();
  };

  hourSlider.addEventListener('input', updateTime);
  updateTime();
}

/**
 * Day of Week Selector
 */
function initDaySelector() {
  const pills = document.querySelectorAll('.day-pill-btn');
  const dayInput = document.getElementById('day-of-week');

  pills.forEach(pill => {
    pill.addEventListener('click', () => {
      pills.forEach(p => p.classList.remove('active'));
      pill.classList.add('active');
      dayInput.value = pill.getAttribute('data-day');
      updateLiveRiskMeter();
    });
  });
}

/**
 * Roadway Hazard Toggle Cards
 */
function initHazardToggles() {
  const cards = document.querySelectorAll('.hazard-toggle-card');
  cards.forEach(card => {
    card.addEventListener('click', () => {
      card.classList.toggle('active');
      updateLiveRiskMeter();
    });
  });
}

/**
 * Real-time Client-Side Environmental Hazard Preview
 */
function updateLiveRiskMeter() {
  const temp = parseFloat(document.getElementById('temperature')?.value || 70);
  const vis = parseFloat(document.getElementById('visibility')?.value || 10);
  const precip = parseFloat(document.getElementById('precipitation')?.value || 0);
  const wind = parseFloat(document.getElementById('wind-speed')?.value || 5);
  const hour = parseInt(document.getElementById('hour')?.value || 12, 10);

  let score = 15;
  if (temp < 32) score += 20;
  if (vis < 1.0) score += 25;
  else if (vis < 3.0) score += 12;
  if (precip > 0.15) score += 20;
  if (wind > 25) score += 15;

  const activeHazards = document.querySelectorAll('.hazard-toggle-card.active');
  activeHazards.forEach(card => {
    const field = card.getAttribute('data-field');
    if (field === 'Junction' || field === 'Railway') score += 18;
    else if (field === 'Traffic_Calming' || field === 'Bump') score -= 12;
    else score += 6;
  });

  if ((hour >= 7 && hour <= 9) || (hour >= 16 && hour <= 19)) score += 14;
  else if (hour >= 22 || hour <= 4) score += 12;

  const clamped = Math.min(100, Math.max(8, score));
  const fill = document.getElementById('live-risk-fill');
  const label = document.getElementById('live-risk-label');

  if (fill && label) {
    fill.style.width = `${clamped}%`;
    let cat = 'Low';
    let color = '#10b981';
    if (clamped >= 70) { cat = 'Critical'; color = '#ef4444'; }
    else if (clamped >= 50) { cat = 'High'; color = '#f97316'; }
    else if (clamped >= 30) { cat = 'Moderate'; color = '#f59e0b'; }

    label.textContent = `${clamped} / 100 (${cat})`;
    label.style.color = color;
  }
}

/**
 * Load predefined incident preset into inputs and sync UI
 */
function loadPreset(presetData) {
  if (!presetData) return;

  // Continuous sliders
  sliderConfigs.forEach(({ sliderId, inputId, badgeId, format }) => {
    const slider = document.getElementById(sliderId);
    const input = document.getElementById(inputId);
    const badge = document.getElementById(badgeId);
    const key = input.name;

    if (presetData[key] !== undefined) {
      input.value = presetData[key];
      if (slider) slider.value = presetData[key];
      if (badge && format) badge.textContent = format(presetData[key]);
    }
  });

  // Hour
  if (presetData['Hour'] !== undefined) {
    const hourSlider = document.getElementById('hour-slider');
    const hourInput = document.getElementById('hour');
    if (hourSlider && hourInput) {
      hourSlider.value = presetData['Hour'];
      hourInput.value = presetData['Hour'];
      hourSlider.dispatchEvent(new Event('input'));
    }
  }

  // Day of week
  if (presetData['Day_of_Week'] !== undefined) {
    const day = String(presetData['Day_of_Week']);
    const pills = document.querySelectorAll('.day-pill-btn');
    const dayInput = document.getElementById('day-of-week');
    if (dayInput) dayInput.value = day;
    pills.forEach(pill => {
      pill.classList.toggle('active', pill.getAttribute('data-day') === day);
    });
  }

  // Hazards
  const hazardCards = document.querySelectorAll('.hazard-toggle-card');
  hazardCards.forEach(card => {
    const field = card.getAttribute('data-field');
    const isActive = Boolean(presetData[field]);
    card.classList.toggle('active', isActive);
  });

  updateLiveRiskMeter();
}

/**
 * Build payload dictionary for POST /predict
 */
function getFormData() {
  const data = {
    'Temperature(F)': parseFloat(document.getElementById('temperature')?.value || 70),
    'Wind_Chill(F)': parseFloat(document.getElementById('wind-chill')?.value || 70),
    'Humidity(%)': parseFloat(document.getElementById('humidity')?.value || 50),
    'Pressure(in)': parseFloat(document.getElementById('pressure')?.value || 29.92),
    'Visibility(mi)': parseFloat(document.getElementById('visibility')?.value || 10),
    'Wind_Speed(mph)': parseFloat(document.getElementById('wind-speed')?.value || 5),
    'Precipitation(in)': parseFloat(document.getElementById('precipitation')?.value || 0),
    'Hour': parseInt(document.getElementById('hour')?.value || 12, 10),
    'Day_of_Week': parseInt(document.getElementById('day-of-week')?.value || 2, 10)
  };

  // Checkbox/hazard cards
  const hazardCards = document.querySelectorAll('.hazard-toggle-card');
  hazardCards.forEach(card => {
    const field = card.getAttribute('data-field');
    data[field] = card.classList.contains('active');
  });

  return data;
}

function resetForm() {
  formElement.reset();
  document.querySelectorAll('.hazard-toggle-card').forEach(c => c.classList.remove('active'));
  document.getElementById('hour-slider').value = 12;
  document.getElementById('hour-slider').dispatchEvent(new Event('input'));
  sliderConfigs.forEach(({ sliderId, inputId, badgeId, format }) => {
    const s = document.getElementById(sliderId);
    const i = document.getElementById(inputId);
    const b = document.getElementById(badgeId);
    if (s && i) {
      s.value = i.defaultValue;
      if (b && format) b.textContent = format(s.value);
    }
  });
  clearResults();
  updateLiveRiskMeter();
}

document.addEventListener('DOMContentLoaded', () => {
  initSliderSync();
  initTimeClock();
  initDaySelector();
  initHazardToggles();
  updateLiveRiskMeter();

  const resetBtn = document.getElementById('btn-reset-form');
  if (resetBtn) resetBtn.addEventListener('click', (e) => {
    e.preventDefault();
    resetForm();
  });
});
