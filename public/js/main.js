/**
 * CrashGuard AI - Core Application Controller
 * Resolves Backend API URL dynamically from Vercel Environment Variables (via /api/config or window.__ENV__),
 * supports local development fallback (http://localhost:8000), and allows manual overrides via settings modal.
 * ZERO HARDCODED API URLS.
 */

// Local fallback incident presets for evaluation
const PRESETS_DATA = {
  winter_blizzard: {
    "Temperature(F)": 22.0,
    "Wind_Chill(F)": 12.0,
    "Humidity(%)": 92.0,
    "Pressure(in)": 29.10,
    "Visibility(mi)": 0.8,
    "Wind_Speed(mph)": 36.0,
    "Precipitation(in)": 0.28,
    "Amenity": false,
    "Bump": false,
    "Crossing": false,
    "Give_Way": false,
    "Junction": true,
    "No_Exit": false,
    "Railway": true,
    "Roundabout": false,
    "Station": false,
    "Stop": false,
    "Traffic_Calming": false,
    "Traffic_Signal": false,
    "Hour": 22,
    "Day_of_Week": 4
  },
  rush_hour_rain: {
    "Temperature(F)": 52.0,
    "Wind_Chill(F)": 50.0,
    "Humidity(%)": 85.0,
    "Pressure(in)": 29.80,
    "Visibility(mi)": 2.5,
    "Wind_Speed(mph)": 16.0,
    "Precipitation(in)": 0.18,
    "Amenity": true,
    "Bump": false,
    "Crossing": true,
    "Give_Way": false,
    "Junction": true,
    "No_Exit": false,
    "Railway": false,
    "Roundabout": false,
    "Station": true,
    "Stop": false,
    "Traffic_Calming": false,
    "Traffic_Signal": true,
    "Hour": 17,
    "Day_of_Week": 3
  },
  foggy_crossroad: {
    "Temperature(F)": 48.0,
    "Wind_Chill(F)": 48.0,
    "Humidity(%)": 95.0,
    "Pressure(in)": 30.05,
    "Visibility(mi)": 0.9,
    "Wind_Speed(mph)": 4.0,
    "Precipitation(in)": 0.0,
    "Amenity": true,
    "Bump": false,
    "Crossing": true,
    "Give_Way": true,
    "Junction": false,
    "No_Exit": false,
    "Railway": false,
    "Roundabout": false,
    "Station": true,
    "Stop": true,
    "Traffic_Calming": true,
    "Traffic_Signal": false,
    "Hour": 7,
    "Day_of_Week": 1
  },
  sunny_suburban: {
    "Temperature(F)": 74.0,
    "Wind_Chill(F)": 74.0,
    "Humidity(%)": 45.0,
    "Pressure(in)": 30.12,
    "Visibility(mi)": 10.0,
    "Wind_Speed(mph)": 6.0,
    "Precipitation(in)": 0.0,
    "Amenity": true,
    "Bump": true,
    "Crossing": true,
    "Give_Way": false,
    "Junction": false,
    "No_Exit": false,
    "Railway": false,
    "Roundabout": false,
    "Station": false,
    "Stop": false,
    "Traffic_Calming": true,
    "Traffic_Signal": false,
    "Hour": 13,
    "Day_of_Week": 2
  }
};

class AppController {
  constructor() {
    this.apiUrl = '';
    this.healthCheckTimer = null;
    this.coldStartTimeout = null;
    this.initElements();
    this.bindEvents();
    this.bootstrap();
  }

  async bootstrap() {
    this.apiUrl = await this.resolveInitialApiUrl();
    if (this.apiUrl) {
      this.startHealthChecks();
    } else {
      this.setNotConfiguredState();
    }
  }

  /**
   * Resolves the Backend API URL dynamically from:
   * 1. window.__ENV__.BACKEND_API_URL (injected by Vercel build script)
   * 2. localStorage override (if user changed it in Settings modal)
   * 3. Vercel Serverless Function GET /api/config (reads process.env.BACKEND_API_URL or API_URL)
   * 4. localhost:8000 if running locally
   */
  async resolveInitialApiUrl() {
    // 1. Check build-time injected environment variable
    if (window.__ENV__ && window.__ENV__.BACKEND_API_URL && window.__ENV__.BACKEND_API_URL.trim()) {
      const url = window.__ENV__.BACKEND_API_URL.trim().replace(/\/+$/, '');
      console.log('[CrashGuard] Resolved API URL from build-time window.__ENV__:', url);
      return url;
    }

    // 2. Check localStorage override
    const saved = localStorage.getItem('CRASHGUARD_API_URL');
    if (saved && saved.trim()) {
      console.log('[CrashGuard] Resolved API URL from localStorage:', saved.trim());
      return saved.trim().replace(/\/+$/, '');
    }

    // 3. Query Vercel Serverless Function /api/config
    try {
      const resp = await fetch('/api/config', {
        signal: AbortSignal.timeout(2500)
      });
      if (resp.ok) {
        const data = await resp.json();
        if (data.apiUrl && data.apiUrl.trim()) {
          const url = data.apiUrl.trim().replace(/\/+$/, '');
          console.log('[CrashGuard] Resolved API URL from Vercel /api/config:', url);
          return url;
        }
      }
    } catch (e) {
      // Running outside Vercel or locally
    }

    // 4. Check for local development
    const host = window.location.hostname;
    if (host === 'localhost' || host === '127.0.0.1') {
      console.log('[CrashGuard] Localhost detected, defaulting to http://localhost:8000');
      return 'http://localhost:8000';
    }

    // No hardcoded URL
    console.warn('[CrashGuard] No backend API URL configured.');
    return '';
  }

  setNotConfiguredState() {
    if (this.healthDot) this.healthDot.className = 'status-dot status-offline';
    if (this.healthText) this.healthText.textContent = 'Configure API (Click ⚙️)';
  }

  initElements() {
    this.healthDot = document.getElementById('health-dot');
    this.healthText = document.getElementById('health-status-text');
    this.healthPill = document.getElementById('backend-health-pill');
    this.coldStartBanner = document.getElementById('cold-start-banner');
    this.form = document.getElementById('incident-form');

    // Settings Modal
    this.settingsModal = document.getElementById('settings-modal');
    this.apiUrlInput = document.getElementById('api-url-input');
    this.testStatusMsg = document.getElementById('test-status-msg');
  }

  bindEvents() {
    // Form submission
    if (this.form) {
      this.form.addEventListener('submit', (e) => this.handleFormSubmit(e));
    }

    // Presets
    const presetChips = document.querySelectorAll('.preset-chip');
    presetChips.forEach(chip => {
      chip.addEventListener('click', () => {
        presetChips.forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        const presetKey = chip.getAttribute('data-preset');
        if (PRESETS_DATA[presetKey]) {
          loadPreset(PRESETS_DATA[presetKey]);
          this.executePrediction(PRESETS_DATA[presetKey]);
        }
      });
    });

    // Cold-start banner dismiss
    const dismissColdStart = document.getElementById('btn-dismiss-cold-start');
    if (dismissColdStart) {
      dismissColdStart.addEventListener('click', () => {
        this.coldStartBanner.style.display = 'none';
      });
    }

    // Settings Modal triggers
    if (this.healthPill) {
      this.healthPill.addEventListener('click', () => this.openSettingsModal());
    }
    const openSettingsBtn = document.getElementById('btn-open-settings');
    if (openSettingsBtn) {
      openSettingsBtn.addEventListener('click', () => this.openSettingsModal());
    }

    const closeSettingsBtn = document.getElementById('btn-close-settings');
    const cancelSettingsBtn = document.getElementById('btn-cancel-settings');
    if (closeSettingsBtn) closeSettingsBtn.addEventListener('click', () => this.closeSettingsModal());
    if (cancelSettingsBtn) cancelSettingsBtn.addEventListener('click', () => this.closeSettingsModal());

    // Settings modal quick actions
    const setLocalBtn = document.getElementById('btn-set-local');
    if (setLocalBtn) {
      setLocalBtn.addEventListener('click', () => {
        this.apiUrlInput.value = 'http://localhost:8000';
      });
    }
    const resetEnvBtn = document.getElementById('btn-reset-env');
    if (resetEnvBtn) {
      resetEnvBtn.addEventListener('click', async () => {
        localStorage.removeItem('CRASHGUARD_API_URL');
        this.testStatusMsg.textContent = 'Reloading from environment...';
        this.testStatusMsg.style.color = '#38bdf8';
        const envUrl = await this.resolveInitialApiUrl();
        this.apiUrlInput.value = envUrl;
        if (envUrl) {
          this.testStatusMsg.textContent = `Loaded from Vercel Environment: ${envUrl}`;
          this.testStatusMsg.style.color = '#10b981';
        } else {
          this.testStatusMsg.textContent = 'No BACKEND_API_URL found in Vercel environment variables.';
          this.testStatusMsg.style.color = '#f59e0b';
        }
      });
    }

    // Test ping inside modal
    const testPingBtn = document.getElementById('btn-test-ping');
    if (testPingBtn) {
      testPingBtn.addEventListener('click', () => this.testConnectionInModal());
    }

    // Save settings
    const saveSettingsBtn = document.getElementById('btn-save-settings');
    if (saveSettingsBtn) {
      saveSettingsBtn.addEventListener('click', () => this.saveSettings());
    }
  }

  async checkBackendHealth() {
    if (!this.apiUrl) {
      this.setNotConfiguredState();
      return;
    }

    const startTime = performance.now();
    try {
      const response = await fetch(`${this.apiUrl}/health`, {
        method: 'GET',
        headers: { 'Accept': 'application/json' },
        signal: AbortSignal.timeout(6000)
      });

      const latency = Math.round(performance.now() - startTime);

      if (response.ok) {
        this.healthDot.className = 'status-dot status-online';
        this.healthText.textContent = `Online (${latency}ms)`;
        this.coldStartBanner.style.display = 'none';
      } else {
        this.healthDot.className = 'status-dot status-waking';
        this.healthText.textContent = `Waking up... (${response.status})`;
      }
    } catch (err) {
      this.healthDot.className = 'status-dot status-offline';
      this.healthText.textContent = 'Backend Offline';
    }
  }

  startHealthChecks() {
    if (this.healthCheckTimer) clearInterval(this.healthCheckTimer);
    this.checkBackendHealth();
    this.healthCheckTimer = setInterval(() => this.checkBackendHealth(), 25000);
  }

  async handleFormSubmit(event) {
    event.preventDefault();
    const payload = getFormData();
    if (!payload) return;
    await this.executePrediction(payload);
  }

  async executePrediction(payload) {
    if (!this.apiUrl) {
      alert(
        'Backend API URL is not configured!\n\n' +
        'Please set the BACKEND_API_URL environment variable in your Vercel Project Settings, ' +
        'or enter your backend URL in the API Settings (⚙️) modal.'
      );
      this.openSettingsModal();
      return;
    }

    showLoadingState();

    // Trigger cold-start alert if taking > 3.5 seconds
    this.coldStartTimeout = setTimeout(() => {
      this.coldStartBanner.style.display = 'flex';
    }, 3500);

    try {
      const response = await fetch(`${this.apiUrl}/predict`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        body: JSON.stringify(payload),
        signal: AbortSignal.timeout(45000) // generous timeout for Render free tier spin-up
      });

      clearTimeout(this.coldStartTimeout);
      this.coldStartBanner.style.display = 'none';

      if (!response.ok) {
        const errorBody = await response.json().catch(() => ({}));
        throw new Error(errorBody.detail || `Server error (${response.status})`);
      }

      const result = await response.json();
      displayPredictionResult(result);
      this.healthDot.className = 'status-dot status-online';
      this.healthText.textContent = 'Online';

    } catch (err) {
      clearTimeout(this.coldStartTimeout);
      hideLoadingState();
      console.error('Prediction request error:', err);

      let errorMsg = err.message;
      if (err.name === 'TimeoutError' || err.message.includes('fetch')) {
        errorMsg = `Connection failed to ${this.apiUrl}. The server may be waking up or offline.`;
        this.coldStartBanner.style.display = 'flex';
      }

      alert(`Assessment Error: ${errorMsg}\n\nTip: Click the connection badge (top-right) or ⚙️ icon to verify or change the API URL.`);
    }
  }

  openSettingsModal() {
    this.apiUrlInput.value = this.apiUrl || '';
    this.testStatusMsg.textContent = 'Click "Test Ping" to verify connection.';
    this.testStatusMsg.style.color = '#94a3b8';
    this.settingsModal.style.display = 'flex';
  }

  closeSettingsModal() {
    this.settingsModal.style.display = 'none';
  }

  async testConnectionInModal() {
    const url = this.apiUrlInput.value.trim().replace(/\/+$/, '');
    if (!url) {
      this.testStatusMsg.textContent = 'Please enter an API URL first.';
      this.testStatusMsg.style.color = '#f59e0b';
      return;
    }

    this.testStatusMsg.textContent = 'Testing connection...';
    this.testStatusMsg.style.color = '#38bdf8';

    const startTime = performance.now();
    try {
      const resp = await fetch(`${url}/health`, {
        signal: AbortSignal.timeout(8000)
      });
      const latency = Math.round(performance.now() - startTime);

      if (resp.ok) {
        const data = await resp.json();
        this.testStatusMsg.textContent = `✓ Success! Status: ${data.status} (${latency}ms)`;
        this.testStatusMsg.style.color = '#10b981';
      } else {
        this.testStatusMsg.textContent = `⚠ Server responded with status ${resp.status}`;
        this.testStatusMsg.style.color = '#f59e0b';
      }
    } catch (e) {
      this.testStatusMsg.textContent = `✕ Connection failed: ${e.message}`;
      this.testStatusMsg.style.color = '#ef4444';
    }
  }

  saveSettings() {
    const newUrl = this.apiUrlInput.value.trim().replace(/\/+$/, '');
    if (!newUrl) {
      localStorage.removeItem('CRASHGUARD_API_URL');
      this.apiUrl = '';
      this.setNotConfiguredState();
      this.closeSettingsModal();
      return;
    }
    this.apiUrl = newUrl;
    localStorage.setItem('CRASHGUARD_API_URL', newUrl);
    this.closeSettingsModal();
    this.startHealthChecks();
  }
}

// Instantiate on load
document.addEventListener('DOMContentLoaded', () => {
  window.app = new AppController();
});
