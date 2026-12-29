"use strict";
const assert = require("assert");
const { formatBytes, scaledDimensions, clampQuality, outputName, savingsPercent, isSupportedImage } = require("../app.js");

// formatBytes
assert.strictEqual(formatBytes(0), "0 B");
assert.strictEqual(formatBytes(512), "512 B");
assert.strictEqual(formatBytes(1536), "1.5 KB");
assert.strictEqual(formatBytes(5 * 1024 * 1024), "5.0 MB");
assert.strictEqual(formatBytes(-5), "0 B");

// scaledDimensions: downscale keeps ratio, never upscales
assert.deepStrictEqual(scaledDimensions(4000, 3000, 1600, 0), { width: 1600, height: 1200 });
assert.deepStrictEqual(scaledDimensions(800, 600, 1600, 0), { width: 800, height: 600 });
assert.deepStrictEqual(scaledDimensions(1000, 500, 0, 0), { width: 1000, height: 500 });
assert.deepStrictEqual(scaledDimensions(1920, 1080, 0, 720), { width: 1280, height: 720 });

// clampQuality
assert.strictEqual(clampQuality(0.8), 0.8);
assert.strictEqual(clampQuality(2), 1);
assert.strictEqual(clampQuality(0), 0.05);
assert.strictEqual(clampQuality("x"), 0.8);

// outputName
assert.strictEqual(outputName("photo.PNG", "image/jpeg"), "photo-compressed.jpg");
assert.strictEqual(outputName("my pic", "image/webp"), "my pic-compressed.webp");
assert.strictEqual(outputName("", "image/png"), "image-compressed.png");

// savingsPercent
assert.strictEqual(savingsPercent(1000, 250), 75);
assert.strictEqual(savingsPercent(0, 0), 0);
assert.strictEqual(savingsPercent(100, 120), -20);

// isSupportedImage
assert.strictEqual(isSupportedImage({ type: "image/png" }), true);
assert.strictEqual(isSupportedImage({ type: "application/pdf" }), false);
assert.strictEqual(isSupportedImage(null), false);

console.log("All tests passed ✅");
