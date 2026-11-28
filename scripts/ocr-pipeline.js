// ocr-pipeline.js
// ------------------------------------------------------------
// Purpose: 1️⃣ Detect regions of interest in an image using Openthai (or any custom model)
//          2️⃣ Crop those regions and send each crop to Google Cloud Vision OCR.
//          3️⃣ Combine OCR results + bounding boxes into a structured JSON output.
// ------------------------------------------------------------
// NOTE: This script assumes you have:
//   • A service‑account JSON key for Google Cloud Vision and the env var
//       GOOGLE_APPLICATION_CREDENTIALS set to its path.
//   • An Openthai detection function (replace the stub with your actual model).
//   • Node.js >= 14, plus the npm packages: @google-cloud/vision, sharp
// ------------------------------------------------------------

const fs = require('fs');
const path = require('path');
const sharp = require('sharp');
const { ImageAnnotatorClient } = require('@google-cloud/vision');

// -----------------------------------------------------------------
// 1️⃣ Openthai detection placeholder
// -----------------------------------------------------------------
/**
 * Detect regions of interest in the given image buffer.
 * Replace this stub with your real Openthai call – it must return an
 * array of bounding‑box objects: {x, y, width, height}
 */
async function detectRegions(buffer) {
  // ---- Example hard‑coded region (for demo) ----
  // In practice you would call the Openthai API here and return its result.
  return [{ x: 100, y: 80, width: 420, height: 180 }];
}

// -----------------------------------------------------------------
// 2️⃣ OCR via Google Vision
// -----------------------------------------------------------------
const visionClient = new ImageAnnotatorClient();

/**
 * Run OCR on a single image buffer (PNG/JPEG) and return the raw response.
 */
async function ocrBuffer(buffer) {
  const [result] = await visionClient.textDetection({
    image: { content: buffer },
    // Optional language hint – add more languages if needed
    imageContext: { languageHints: ['th', 'en'] },
  });
  return result;
}

/**
 * Convert Vision response to a compact structure.
 */
function parseVisionResult(visionResult) {
  const fullText = visionResult.fullTextAnnotation?.text || '';
  const confidence = visionResult.fullTextAnnotation?.confidence || null;
  const words = (visionResult.textAnnotations || []).slice(1).map(w => {
    const v = w.boundingPoly?.vertices || [];
    const x0 = v[0]?.x || 0;
    const y0 = v[0]?.y || 0;
    const x2 = v[2]?.x || 0;
    const y2 = v[2]?.y || 0;
    return {
      text: w.description,
      bbox: { x: x0, y: y0, width: x2 - x0, height: y2 - y0 },
      confidence: w.confidence || null,
    };
  });
  return { text: fullText.trim(), confidence, words };
}

// -----------------------------------------------------------------
// 3️⃣ Main pipeline
// -----------------------------------------------------------------
async function runPipeline(inputPath) {
  if (!fs.existsSync(inputPath)) {
    console.error('❌ Input file not found:', inputPath);
    process.exit(1);
  }

  const imgBuffer = fs.readFileSync(inputPath);
  // 1️⃣ Detect regions
  const boxes = await detectRegions(imgBuffer);

  // Prepare output container
  const output = {
    sourceImage: path.basename(inputPath),
    timestamp: new Date().toISOString(),
    detections: [],
  };

  // Process each region sequentially (could be parallel with Promise.all)
  for (let i = 0; i < boxes.length; i++) {
    const box = boxes[i];
    // Crop region using sharp
    const cropBuffer = await sharp(imgBuffer)
      .extract({ left: box.x, top: box.y, width: box.width, height: box.height })
      .png()
      .toBuffer();

    // 2️⃣ OCR the cropped buffer
    const visionResult = await ocrBuffer(cropBuffer);
    const ocrData = parseVisionResult(visionResult);

    // 3️⃣ Append to output JSON
    output.detections.push({
      regionId: `r${i + 1}`,
      bbox: { x: box.x, y: box.y, width: box.width, height: box.height },
      ocr: ocrData,
    });
  }

  // Write output JSON to ./output/<name>.json
  const outDir = path.join(__dirname, '..', 'output');
  fs.mkdirSync(outDir, { recursive: true });
  const outPath = path.join(outDir, `${path.parse(inputPath).name}.json`);
  fs.writeFileSync(outPath, JSON.stringify(output, null, 2), 'utf8');
  console.log('✅ OCR pipeline completed. Output written to', outPath);
}

// ------------------------------------------------------------
// CLI entry – usage: node scripts/ocr-pipeline.js <path-to-image-or-html>
// ------------------------------------------------------------
if (require.main === module) {
  const args = process.argv.slice(2);
  if (args.length !== 1) {
    console.error('Usage: node scripts/ocr-pipeline.js <input-file>');
    process.exit(1);
  }
  runPipeline(args[0]).catch(err => {
    console.error('❌ Error during pipeline:', err);
    process.exit(1);
  });
}
