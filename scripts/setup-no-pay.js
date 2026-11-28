// setup-no-pay.js
// This script enforces the No_Pay UI lock.
// It removes any HTML files in EDOK_NUI that are not whitelisted
// and ensures the server runs on port 3333.

const fs = require('fs');
const path = require('path');

// Directory containing UI files
const uiDir = path.join(__dirname, '..', 'EDOK_NUI');
// Whitelisted file (relative to EDOK_NUI)
const whitelist = ['AGENT6_PRESIDENT_SUPREME_COURT_DASHBOARD.html'];

function deleteUnwantedFiles() {
  if (!fs.existsSync(uiDir)) {
    console.error('UI directory does not exist:', uiDir);
    process.exit(1);
  }
  const files = fs.readdirSync(uiDir);
  let removed = [];
  files.forEach(f => {
    const ext = path.extname(f).toLowerCase();
    if (ext === '.html' && !whitelist.includes(f)) {
      const fullPath = path.join(uiDir, f);
      try {
        fs.unlinkSync(fullPath);
        removed.push(f);
      } catch (e) {
        console.error('Failed to delete', f, e);
      }
    }
  });
  if (removed.length) {
    console.log('Removed unwanted UI files:', removed.join(', '));
  } else {
    console.log('No unwanted UI files found.');
  }
}

function enforcePort() {
  const serverPath = path.join(__dirname, '..', 'server.js');
  if (!fs.existsSync(serverPath)) {
    console.error('server.js not found at', serverPath);
    process.exit(1);
  }
  let content = fs.readFileSync(serverPath, 'utf8');
  // Replace any existing PORT definition with 3333
  const portRegex = /const\s+PORT\s*=\s*process\.env\.PORT\s*\|\|\s*\d+;/;
  const newPortLine = 'const PORT = process.env.PORT || 3333;';
  if (portRegex.test(content)) {
    content = content.replace(portRegex, newPortLine);
    fs.writeFileSync(serverPath, content, 'utf8');
    console.log('Enforced server port 3333 in server.js');
  } else {
    console.log('Port definition not found or already set to 3333.');
  }
}

// Execute steps
deleteUnwantedFiles();
enforcePort();

console.log('setup-no-pay completed.');
