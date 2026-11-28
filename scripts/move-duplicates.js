// move-duplicates.js
// Scan a directory for image files, compute SHA‑256 hashes, and move duplicates to a 'Duplicate' folder.
// Usage: node scripts/move-duplicates.js   (hash mode is default)

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

// Configuration – adjust if project layout changes
const BASE_DIR = path.resolve(__dirname, '..', 'EDOK_NUI', 'FOR TEST In EDOK_NUI');
const DUP_DIR = path.resolve(__dirname, '..', 'EDOK_NUI', 'Duplicate');
const IMAGE_EXT = ['.jpg', '.jpeg', '.png', '.bmp', '.gif'];

/** Compute SHA‑256 hash of a file */
function hashFile(filePath) {
  return new Promise((resolve, reject) => {
    const hash = crypto.createHash('sha256');
    const stream = fs.createReadStream(filePath);
    stream.on('error', reject);
    stream.on('data', (data) => hash.update(data));
    stream.on('end', () => resolve(hash.digest('hex')));
  });
}

/** Recursively collect image file paths */
function collectImages(dir) {
  let results = [];
  const entries = fs.readdirSync(dir, { withFileTypes: true });
  for (const entry of entries) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      results = results.concat(collectImages(full));
    } else if (entry.isFile() && IMAGE_EXT.includes(path.extname(entry.name).toLowerCase())) {
      results.push(full);
    }
  }
  return results;
}

async function main() {
  if (!fs.existsSync(BASE_DIR)) {
    console.error('Base directory not found:', BASE_DIR);
    process.exit(1);
  }

  // Ensure duplicate folder exists
  if (!fs.existsSync(DUP_DIR)) {
    fs.mkdirSync(DUP_DIR, { recursive: true });
    console.log('Created Duplicate folder:', DUP_DIR);
  }

  const files = collectImages(BASE_DIR);
  console.log(`Scanning ${files.length} image(s) in ${BASE_DIR}`);

  const hashMap = new Map(); // hash -> original file path
  let moved = 0;

  for (const file of files) {
    try {
      const h = await hashFile(file);
      if (hashMap.has(h)) {
        // duplicate – move to DUP_DIR preserving filename
        const dest = path.join(DUP_DIR, path.basename(file));
        fs.renameSync(file, dest);
        moved++;
        console.log(`Moved duplicate: ${file} → ${dest}`);
      } else {
        hashMap.set(h, file);
      }
    } catch (e) {
      console.error('Error processing', file, e);
    }
  }

  console.log(`Done. ${moved} duplicate file(s) moved to ${DUP_DIR}.`);
}

main();
