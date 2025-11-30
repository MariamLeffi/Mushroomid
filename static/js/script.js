// script.js (version complète)
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const previewContainer = document.getElementById('preview-container');
const analyzeBtn = document.getElementById('analyze-btn');
const uploadForm = document.getElementById('upload-form');
const finalFileInput = document.getElementById('final-file');

// === 1. Gestion du collage (Paste) ===
document.addEventListener('paste', (e) => {
    const items = e.clipboardData?.items;
    if (!items) return;
    
    for (let item of items) {
        if (item.type.startsWith('image/')) {
            e.preventDefault();
            const file = item.getAsFile();
            handleFile(file);
            showPasteFeedback();
            break;
        }
    }
});

function showPasteFeedback() {
    dropZone.classList.add('paste-active');
    setTimeout(() => dropZone.classList.remove('paste-active'), 1000);
}

// === 2. Clique sur la zone → ouvre le sélecteur de fichier ===
dropZone.addEventListener('click', () => {
    if (!document.getElementById('video').srcObject) {
        fileInput.click();
    }
});

// === 3. Drag & Drop ===
['dragover', 'dragenter'].forEach(evt => {
    dropZone.addEventListener(evt, e => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });
});

['dragleave', 'drop'].forEach(evt => {
    dropZone.addEventListener(evt, e => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
    });
});

dropZone.addEventListener('drop', e => {
    const files = e.dataTransfer.files;
    if (files.length) handleFile(files[0]);
});

// === 4. Sélection classique ===
fileInput.addEventListener('change', e => {
    if (e.target.files.length) handleFile(e.target.files[0]);
});

// === 5. Caméra ===
const cameraBtn = document.getElementById('camera-btn');
const modal = document.getElementById('camera-modal');
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const captureBtn = document.getElementById('capture-btn');
const closeBtn = document.querySelector('.close');

cameraBtn.addEventListener('click', async () => {
    modal.style.display = 'block';
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
            video: { facingMode: 'environment' } 
        });
        video.srcObject = stream;
    } catch (err) {
        alert('Erreur d\'accès à la caméra: ' + err.message);
    }
});

closeBtn.onclick = () => {
    modal.style.display = 'none';
    if (video.srcObject) video.srcObject.getTracks().forEach(t => t.stop());
};

captureBtn.addEventListener('click', () => {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    canvas.toBlob(blob => {
        handleFile(blob, 'photo-champignon.jpg');
        modal.style.display = 'none';
        video.srcObject.getTracks().forEach(t => t.stop());
    });
});

// === Fonction commune pour afficher l'image et activer le bouton ===
function handleFile(file, name = null) {
    if (!file.type.startsWith('image/')) {
        alert('Veuillez sélectionner une image valide');
        return;
    }

    const reader = new FileReader();
    reader.onload = e => {
        previewContainer.innerHTML = `
            <div class="preview-success">
                <img src="${e.target.result}" alt="Prévisualisation">
                <p>✓ Image chargée avec succès</p>
            </div>
        `;
        analyzeBtn.disabled = false;

        // Créer un File pour l'envoi
        const finalFile = name ? new File([file], name, { type: file.type }) : file;
        const dt = new DataTransfer();
        dt.items.add(finalFile);
        finalFileInput.files = dt.files;
    };
    reader.readAsDataURL(file);
}

// Fermer la modal en cliquant à l'extérieur
window.onclick = (e) => {
    if (e.target === modal) {
        modal.style.display = 'none';
        if (video.srcObject) video.srcObject.getTracks().forEach(t => t.stop());
    }
};