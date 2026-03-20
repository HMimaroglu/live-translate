const $ = (sel) => document.querySelector(sel);

const webcamEl = $("#webcam");
const resultEl = $("#result");
const noCameraEl = $("#no-camera");
const btnRecord = $("#btn-record");
const btnStop = $("#btn-stop");
const lipSyncToggle = $("#lip-sync-toggle");
const progressSection = $("#progress-section");
const progressFill = $("#progress-fill");
const progressMessage = $("#progress-message");
const resultActions = $("#result-actions");
const btnDownload = $("#btn-download");
const btnNew = $("#btn-new");
const sourceLang = $("#source-lang");
const targetLang = $("#target-lang");
const transcriptSection = $("#transcript-section");
const transcriptOriginal = $("#transcript-original");
const transcriptTranslated = $("#transcript-translated");

let mediaStream = null;
let mediaRecorder = null;
let recordedChunks = [];
let currentJobId = null;

// ─── Init ────────────────────────────────────────────

async function init() {
    await loadLanguages();
    await startCamera();
}

async function loadLanguages() {
    try {
        const res = await fetch("/api/languages");
        const data = await res.json();
        const langs = data.languages;

        // Populate both dropdowns
        [sourceLang, targetLang].forEach((select) => {
            const currentVal = select.value;
            select.innerHTML = "";
            langs.forEach((lang) => {
                const opt = document.createElement("option");
                opt.value = lang.code;
                opt.textContent = lang.name;
                select.appendChild(opt);
            });
            select.value = currentVal || langs[0].code;
        });

        sourceLang.value = "en";
        targetLang.value = "tr";
    } catch (e) {
        console.error("Failed to load languages:", e);
    }
}

async function startCamera() {
    try {
        mediaStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: "user", width: { ideal: 1280 }, height: { ideal: 960 } },
            audio: true,
        });
        webcamEl.srcObject = mediaStream;
        webcamEl.style.display = "";
        noCameraEl.style.display = "none";
        btnRecord.disabled = false;
    } catch (e) {
        console.error("Camera error:", e);
        webcamEl.style.display = "none";
        noCameraEl.style.display = "flex";
    }
}

// ─── Recording ───────────────────────────────────────

btnRecord.addEventListener("click", () => {
    recordedChunks = [];
    mediaRecorder = new MediaRecorder(mediaStream, {
        mimeType: getSupportedMimeType(),
    });

    mediaRecorder.ondataavailable = (e) => {
        if (e.data.size > 0) recordedChunks.push(e.data);
    };

    mediaRecorder.onstop = () => {
        const blob = new Blob(recordedChunks, { type: mediaRecorder.mimeType });
        uploadVideo(blob);
    };

    mediaRecorder.start();
    btnRecord.style.display = "none";
    btnStop.style.display = "";
    btnRecord.classList.add("recording");
});

btnStop.addEventListener("click", () => {
    if (mediaRecorder && mediaRecorder.state !== "inactive") {
        mediaRecorder.stop();
    }
    btnStop.style.display = "none";
    btnRecord.style.display = "";
    btnRecord.classList.remove("recording");
    btnRecord.disabled = true;
});

function getSupportedMimeType() {
    const types = [
        "video/webm;codecs=vp9,opus",
        "video/webm;codecs=vp8,opus",
        "video/webm",
        "video/mp4",
    ];
    for (const t of types) {
        if (MediaRecorder.isTypeSupported(t)) return t;
    }
    return "video/webm";
}

// ─── Upload & Process ────────────────────────────────

async function uploadVideo(blob) {
    // Show progress
    progressSection.style.display = "";
    progressFill.style.width = "0%";
    progressMessage.textContent = "Uploading video...";
    resultActions.style.display = "none";
    resultEl.style.display = "none";
    transcriptSection.style.display = "none";
    webcamEl.style.display = "";

    const formData = new FormData();
    formData.append("video", blob, "recording.webm");
    formData.append("source_lang", sourceLang.value);
    formData.append("target_lang", targetLang.value);
    formData.append("lip_sync", lipSyncToggle.checked);

    try {
        const res = await fetch("/api/translate", {
            method: "POST",
            body: formData,
        });
        const data = await res.json();
        currentJobId = data.job_id;
        pollStatus();
    } catch (e) {
        progressMessage.textContent = `Upload failed: ${e.message}`;
    }
}

async function pollStatus() {
    if (!currentJobId) return;

    try {
        const res = await fetch(`/api/status/${currentJobId}`);
        const data = await res.json();

        progressFill.style.width = `${data.progress}%`;
        progressMessage.textContent = data.message;

        if (data.status === "complete") {
            showResult();
            return;
        }
        if (data.status === "error") {
            progressMessage.textContent = `Error: ${data.message}`;
            btnRecord.disabled = false;
            return;
        }
    } catch (e) {
        console.error("Poll error:", e);
    }

    setTimeout(pollStatus, 1000);
}

function showResult() {
    // Show result video
    webcamEl.style.display = "none";
    resultEl.style.display = "";
    resultEl.src = `/api/download/${currentJobId}`;
    resultEl.load();

    resultActions.style.display = "";
    progressSection.style.display = "none";
}

// ─── Result Actions ──────────────────────────────────

btnDownload.addEventListener("click", () => {
    if (!currentJobId) return;
    const a = document.createElement("a");
    a.href = `/api/download/${currentJobId}`;
    a.download = "translated.mp4";
    a.click();
});

btnNew.addEventListener("click", () => {
    resultEl.style.display = "none";
    resultEl.src = "";
    resultActions.style.display = "none";
    transcriptSection.style.display = "none";
    webcamEl.style.display = "";
    btnRecord.disabled = false;
    currentJobId = null;
});

// ─── Start ───────────────────────────────────────────

init();
