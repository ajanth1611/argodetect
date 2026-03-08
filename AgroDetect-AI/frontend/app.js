const imageInput = document.getElementById("imageInput");
const analyzeBtn = document.getElementById("analyzeBtn");
const cameraBtn = document.getElementById("cameraBtn");
const captureBtn = document.getElementById("captureBtn");
const preview = document.getElementById("preview");
const camera = document.getElementById("camera");
const statusText = document.getElementById("statusText");
const resultCard = document.getElementById("resultCard");
const diseaseName = document.getElementById("diseaseName");
const confidence = document.getElementById("confidence");
const plantCheck = document.getElementById("plantCheck");
const treatment = document.getElementById("treatment");
const prevention = document.getElementById("prevention");
const topPredictions = document.getElementById("topPredictions");
const diseaseMeter = document.getElementById("diseaseMeter");
const plantMeter = document.getElementById("plantMeter");
const languageButtons = document.querySelectorAll(".lang");

const apiBase = window.location.origin.includes("http")
  ? window.location.origin
  : "http://127.0.0.1:5000";

const dictionary = {
  en: {
    tagline: "Smart crop care",
    lead: "Detect leaf disease, reject non-plant images, and get instant treatment guidance.",
    inputTitle: "Upload or Use Camera",
    uploadBtn: "Choose Leaf Image",
    cameraBtn: "Open Camera",
    captureBtn: "Capture Frame",
    analyzeBtn: "Analyze",
    previewTitle: "Selected Image",
    liveTitle: "Live Camera",
    resultTitle: "Diagnosis Report",
    diseaseLabel: "Disease",
    plantScoreLabel: "Plant Confidence",
    diseaseScoreLabel: "Disease Confidence",
    topPredsTitle: "Top Predictions",
    treatmentLabel: "Treatment",
    preventionLabel: "Prevention",
    noImage: "No image selected.",
    ready: "Image ready for analysis.",
    analyzing: "Analyzing image...",
    complete: "Analysis complete.",
    notPlant: "Not a plant leaf",
    cameraError: "Unable to access camera. Please allow permission or upload image.",
  },
  hi: {
    tagline: "स्मार्ट फसल देखभाल",
    lead: "पत्ती रोग पहचानें, गैर-पौधा चित्र अस्वीकार करें, और तुरंत उपचार सलाह पाएं।",
    inputTitle: "अपलोड करें या कैमरा उपयोग करें",
    uploadBtn: "पत्ती फोटो चुनें",
    cameraBtn: "कैमरा खोलें",
    captureBtn: "फ्रेम कैप्चर करें",
    analyzeBtn: "विश्लेषण करें",
    previewTitle: "चयनित चित्र",
    liveTitle: "लाइव कैमरा",
    resultTitle: "रोग रिपोर्ट",
    diseaseLabel: "रोग",
    plantScoreLabel: "पौधा विश्वास",
    diseaseScoreLabel: "रोग विश्वास",
    topPredsTitle: "शीर्ष भविष्यवाणियां",
    treatmentLabel: "उपचार",
    preventionLabel: "रोकथाम",
    noImage: "कोई चित्र चयनित नहीं है।",
    ready: "चित्र विश्लेषण के लिए तैयार है।",
    analyzing: "चित्र का विश्लेषण हो रहा है...",
    complete: "विश्लेषण पूरा हुआ।",
    notPlant: "यह पौधे की पत्ती नहीं है",
    cameraError: "कैमरा नहीं खुल पाया। अनुमति दें या चित्र अपलोड करें।",
  },
  te: {
    tagline: "స్మార్ట్ పంట సంరక్షణ",
    lead: "ఆకు వ్యాధి గుర్తించండి, మొక్క కాని చిత్రాలను తిరస్కరించండి, వెంటనే చికిత్స సూచనలు పొందండి.",
    inputTitle: "అప్లోడ్ చేయండి లేదా కెమెరా వాడండి",
    uploadBtn: "ఆకు చిత్రం ఎంచుకోండి",
    cameraBtn: "కెమెరా తెరవండి",
    captureBtn: "ఫ్రేమ్ క్యాప్చర్",
    analyzeBtn: "విశ్లేషించండి",
    previewTitle: "ఎంచుకున్న చిత్రం",
    liveTitle: "లైవ్ కెమెరా",
    resultTitle: "నిర్ధారణ నివేదిక",
    diseaseLabel: "వ్యాధి",
    plantScoreLabel: "మొక్క నమ్మకం",
    diseaseScoreLabel: "వ్యాధి నమ్మకం",
    topPredsTitle: "అగ్ర ఫలితాలు",
    treatmentLabel: "చికిత్స",
    preventionLabel: "నివారణ",
    noImage: "చిత్రం ఎంచుకోలేదు.",
    ready: "విశ్లేషణకు చిత్రం సిద్ధంగా ఉంది.",
    analyzing: "చిత్రాన్ని విశ్లేషిస్తున్నాం...",
    complete: "విశ్లేషణ పూర్తైంది.",
    notPlant: "ఇది మొక్క ఆకు కాదు",
    cameraError: "కెమెరా యాక్సెస్ కాలేదు. అనుమతి ఇవ్వండి లేదా చిత్రం అప్లోడ్ చేయండి.",
  },
};

let selectedFile = null;
let stream = null;
let currentLanguage = "en";

function t(key) {
  return dictionary[currentLanguage][key] || dictionary.en[key] || key;
}

function applyLanguage(lang) {
  currentLanguage = dictionary[lang] ? lang : "en";
  document.documentElement.lang = currentLanguage;

  document.querySelectorAll("[data-i18n]").forEach((node) => {
    const key = node.getAttribute("data-i18n");
    node.textContent = t(key);
  });

  languageButtons.forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === currentLanguage);
  });

  if (!selectedFile) {
    statusText.textContent = t("noImage");
  }
}

function updateMeters(plantProb = 0, diseaseProb = 0) {
  plantMeter.style.width = `${Math.max(0, Math.min(100, plantProb * 100))}%`;
  diseaseMeter.style.width = `${Math.max(0, Math.min(100, diseaseProb * 100))}%`;
}

function drawTopPredictions(preds = []) {
  topPredictions.innerHTML = "";
  preds.forEach((pred) => {
    const row = document.createElement("div");
    row.className = "pred-row";

    const left = document.createElement("span");
    left.textContent = pred.disease_name;

    const right = document.createElement("span");
    right.textContent = `${(pred.confidence * 100).toFixed(1)}%`;

    row.append(left, right);
    topPredictions.appendChild(row);
  });
}

function fileFromBlob(blob) {
  return new File([blob], `capture-${Date.now()}.jpg`, { type: "image/jpeg" });
}

imageInput.addEventListener("change", (event) => {
  selectedFile = event.target.files[0] || null;

  if (!selectedFile) {
    analyzeBtn.disabled = true;
    statusText.textContent = t("noImage");
    return;
  }

  const reader = new FileReader();
  reader.onload = (e) => {
    preview.src = e.target.result;
    preview.style.display = "block";
  };
  reader.readAsDataURL(selectedFile);

  analyzeBtn.disabled = false;
  statusText.textContent = t("ready");
});

cameraBtn.addEventListener("click", async () => {
  if (stream) return;

  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
    camera.srcObject = stream;
    camera.style.display = "block";
    captureBtn.disabled = false;
  } catch {
    statusText.textContent = t("cameraError");
  }
});

captureBtn.addEventListener("click", () => {
  if (!stream) return;

  const canvas = document.createElement("canvas");
  canvas.width = camera.videoWidth || 640;
  canvas.height = camera.videoHeight || 480;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(camera, 0, 0, canvas.width, canvas.height);

  canvas.toBlob((blob) => {
    if (!blob) return;
    selectedFile = fileFromBlob(blob);
    preview.src = URL.createObjectURL(blob);
    preview.style.display = "block";
    analyzeBtn.disabled = false;
    statusText.textContent = t("ready");
  }, "image/jpeg", 0.92);
});

analyzeBtn.addEventListener("click", async () => {
  if (!selectedFile) return;

  statusText.textContent = t("analyzing");
  analyzeBtn.disabled = true;

  const formData = new FormData();
  formData.append("image", selectedFile);
  formData.append("lang", currentLanguage);

  try {
    const response = await fetch(`${apiBase}/api/predict`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok || data.status === "error") {
      throw new Error(data.message || "Prediction failed.");
    }

    resultCard.classList.add("visible");
    plantCheck.textContent = `${(data.plant_confidence * 100).toFixed(1)}%`;
    updateMeters(data.plant_confidence, data.confidence || 0);

    if (data.status === "rejected") {
      diseaseName.textContent = t("notPlant");
      confidence.textContent = "-";
      treatment.textContent = data.message;
      prevention.textContent = "Capture a clear single leaf image in good lighting.";
      drawTopPredictions([]);
      statusText.textContent = data.message;
      return;
    }

    diseaseName.textContent = data.disease_name;
    confidence.textContent = `${(data.confidence * 100).toFixed(1)}%`;
    treatment.textContent = data.treatment;
    prevention.textContent = data.prevention;
    drawTopPredictions(data.top_predictions || []);
    statusText.textContent = t("complete");
  } catch (error) {
    statusText.textContent = error.message;
  } finally {
    analyzeBtn.disabled = false;
  }
});

languageButtons.forEach((btn) => {
  btn.addEventListener("click", () => applyLanguage(btn.dataset.lang));
});

applyLanguage("en");
