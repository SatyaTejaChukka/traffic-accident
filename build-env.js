const fs = require('fs');
const path = require('path');

const apiUrl = (
  process.env.BACKEND_API_URL ||
  process.env.API_URL ||
  process.env.NEXT_PUBLIC_API_URL ||
  process.env.VITE_API_URL ||
  ''
).trim().replace(/\/+$/, '');

const content = `// Injected at build time by Vercel environment variables
window.__ENV__ = Object.assign(window.__ENV__ || {}, {
  BACKEND_API_URL: ${JSON.stringify(apiUrl)}
});
`;

const targets = [
  path.join(__dirname, 'frontend', 'js', 'env-config.js'),
  path.join(__dirname, 'js', 'env-config.js')
];

targets.forEach(target => {
  try {
    const dir = path.dirname(target);
    if (fs.existsSync(dir)) {
      fs.writeFileSync(target, content, 'utf8');
      console.log(`[CrashGuard Build] Injected BACKEND_API_URL into ${target}`);
    }
  } catch (err) {
    console.warn(`[CrashGuard Build] Could not write to ${target}:`, err.message);
  }
});
