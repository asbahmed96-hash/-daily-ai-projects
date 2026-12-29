"use strict";
/* Browser Image Compressor — pure helpers + browser UI. No libraries, no upload. */

function formatBytes(bytes) {
  if (!Number.isFinite(bytes) || bytes < 0) return "0 B";
  if (bytes < 1024) return Math.round(bytes) + " B";
  var units = ["KB", "MB", "GB"];
  var value = bytes / 1024;
  var i = 0;
  while (value >= 1024 && i < units.length - 1) { value /= 1024; i++; }
  return (value >= 100 ? value.toFixed(0) : value.toFixed(1)) + " " + units[i];
}

/* Scale down to maxWidth/maxHeight, never scale up, keep aspect ratio. */
function scaledDimensions(width, height, maxWidth, maxHeight) {
  width = Math.max(1, Math.round(width) || 1);
  height = Math.max(1, Math.round(height) || 1);
  var scale = 1;
  if (maxWidth > 0) scale = Math.min(scale, maxWidth / width);
  if (maxHeight > 0) scale = Math.min(scale, maxHeight / height);
  if (scale >= 1) return { width: width, height: height };
  return {
    width: Math.max(1, Math.round(width * scale)),
    height: Math.max(1, Math.round(height * scale))
  };
}

function clampQuality(quality) {
  var q = Number(quality);
  if (!Number.isFinite(q)) return 0.8;
  return Math.min(1, Math.max(0.05, q));
}

var EXTENSIONS = { "image/jpeg": "jpg", "image/webp": "webp", "image/png": "png" };

function outputName(originalName, mimeType) {
  var ext = EXTENSIONS[mimeType] || "jpg";
  var base = String(originalName || "image").replace(/\.[^.]+$/, "").trim() || "image";
  return base + "-compressed." + ext;
}

function savingsPercent(originalBytes, compressedBytes) {
  if (!originalBytes || originalBytes <= 0) return 0;
  return Math.round((1 - compressedBytes / originalBytes) * 100);
}

function isSupportedImage(file) {
  return !!file && typeof file.type === "string" && file.type.indexOf("image/") === 0;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { formatBytes, scaledDimensions, clampQuality, outputName, savingsPercent, isSupportedImage };
}

/* ---------------- Browser UI ---------------- */
if (typeof document !== "undefined") {
  var input = document.getElementById("fileInput");
  var drop = document.getElementById("dropZone");
  var list = document.getElementById("results");
  var summary = document.getElementById("summary");
  var qualityInput = document.getElementById("quality");
  var qualityValue = document.getElementById("qualityValue");
  var maxWidthInput = document.getElementById("maxWidth");
  var formatSelect = document.getElementById("format");
  var totals = { before: 0, after: 0, count: 0 };

  qualityInput.addEventListener("input", function () {
    qualityValue.textContent = qualityInput.value + "%";
  });

  drop.addEventListener("click", function () { input.click(); });
  drop.addEventListener("dragover", function (e) { e.preventDefault(); drop.classList.add("over"); });
  drop.addEventListener("dragleave", function () { drop.classList.remove("over"); });
  drop.addEventListener("drop", function (e) {
    e.preventDefault(); drop.classList.remove("over");
    handleFiles(e.dataTransfer.files);
  });
  input.addEventListener("change", function () { handleFiles(input.files); input.value = ""; });

  function handleFiles(files) {
    Array.prototype.forEach.call(files, function (file) {
      if (!isSupportedImage(file)) { addMessage("⚠️ «" + file.name + "» مش صورة مدعومة، اتخطّيتها."); return; }
      compress(file).catch(function () { addMessage("⚠️ مقدرتش أضغط «" + file.name + "»."); });
    });
  }

  function addMessage(text) {
    var li = document.createElement("li");
    li.className = "msg"; li.textContent = text; list.prepend(li);
  }

  function compress(file) {
    return createImageBitmap(file).then(function (bitmap) {
      var maxWidth = parseInt(maxWidthInput.value, 10) || 0;
      var dims = scaledDimensions(bitmap.width, bitmap.height, maxWidth, 0);
      var canvas = document.createElement("canvas");
      canvas.width = dims.width; canvas.height = dims.height;
      var ctx = canvas.getContext("2d");
      if (formatSelect.value === "image/jpeg") { ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, dims.width, dims.height); }
      ctx.drawImage(bitmap, 0, 0, dims.width, dims.height);
      if (bitmap.close) bitmap.close();
      return new Promise(function (resolve, reject) {
        canvas.toBlob(function (blob) {
          if (!blob) { reject(new Error("toBlob failed")); return; }
          showResult(file, blob, dims); resolve();
        }, formatSelect.value, clampQuality(qualityInput.value / 100));
      });
    });
  }

  function showResult(file, blob, dims) {
    totals.before += file.size; totals.after += blob.size; totals.count++;
    summary.textContent = "اتضغطت " + totals.count + " صورة: من " + formatBytes(totals.before) +
      " لـ " + formatBytes(totals.after) + " (وفّرت " + savingsPercent(totals.before, totals.after) + "%)";

    var li = document.createElement("li"); li.className = "card";
    var img = document.createElement("img"); img.alt = file.name;
    var url = URL.createObjectURL(blob); img.src = url;
    var info = document.createElement("div");
    var name = document.createElement("strong"); name.textContent = outputName(file.name, blob.type);
    var meta = document.createElement("p");
    meta.textContent = dims.width + "×" + dims.height + " — " + formatBytes(file.size) + " ← " +
      formatBytes(blob.size) + " (" + savingsPercent(file.size, blob.size) + "% أصغر)";
    var link = document.createElement("a");
    link.href = url; link.download = outputName(file.name, blob.type); link.textContent = "⬇️ تنزيل";
    info.append(name, meta, link);
    li.append(img, info);
    list.prepend(li);
  }
}
