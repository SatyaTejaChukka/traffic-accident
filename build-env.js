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

// 1. Update frontend/js/env-config.js
const frontendJsDir = path.join(__dirname, 'frontend', 'js');
if (fs.existsSync(frontendJsDir)) {
  fs.writeFileSync(path.join(frontendJsDir, 'env-config.js'), envScriptContent, 'utf8');
}

// 2. Prepare "public" output directory expected by Vercel
const publicDir = path.join(__dirname, 'public');
const sourceFrontendDir = path.join(__dirname, 'frontend');

if (fs.existsSync(sourceFrontendDir)) {
  if (!fs.existsSync(publicDir)) {
    fs.mkdirSync(publicDir, { recursive: true });
  }

  // Copy all frontend assets into public
  fs.cpSync(sourceFrontendDir, publicDir, { recursive: true });

  // Update public/js/env-config.js
  const publicJsDir = path.join(publicDir, 'js');
  if (!fs.existsSync(publicJsDir)) {
    fs.mkdirSync(publicJsDir, { recursive: true });
  }
  fs.writeFileSync(path.join(publicJsDir, 'env-config.js'), envScriptContent, 'utf8');

  console.log(`[CrashGuard Build] Successfully generated output directory "public"`);
  console.log(`[CrashGuard Build] Injected BACKEND_API_URL: "${apiUrl ? apiUrl : '(empty - will resolve via /api/config or manual settings)'}"`);
}
