const fs = require('fs');
const path = require('path');

const apiUrl = (
  process.env.BACKEND_API_URL ||
  process.env.API_URL ||
  process.env.NEXT_PUBLIC_API_URL ||
  process.env.VITE_API_URL ||
  ''
).trim().replace(/\/+$/, '');

const envScriptContent = `// Injected at build time by Vercel environment variables
window.__ENV__ = Object.assign(window.__ENV__ || {}, {
  BACKEND_API_URL: ${JSON.stringify(apiUrl)}
});
`;

// 1. Update js/env-config.js
const jsDir = path.join(__dirname, 'js');
if (fs.existsSync(jsDir)) {
  fs.writeFileSync(path.join(jsDir, 'env-config.js'), envScriptContent, 'utf8');
}

// 2. Prepare public directory
const publicDir = path.join(__dirname, 'public');
if (!fs.existsSync(publicDir)) {
  fs.mkdirSync(publicDir, { recursive: true });
}

// Copy current directory assets (except public itself) into public
const entries = fs.readdirSync(__dirname, { withFileTypes: true });
entries.forEach(entry => {
  if (entry.name !== 'public' && entry.name !== 'node_modules' && entry.name !== '.git') {
    const src = path.join(__dirname, entry.name);
    const dest = path.join(publicDir, entry.name);
    fs.cpSync(src, dest, { recursive: true });
  }
});

const publicJsDir = path.join(publicDir, 'js');
if (fs.existsSync(publicJsDir)) {
  fs.writeFileSync(path.join(publicJsDir, 'env-config.js'), envScriptContent, 'utf8');
}

console.log(`[CrashGuard Build] Generated public directory in frontend`);
