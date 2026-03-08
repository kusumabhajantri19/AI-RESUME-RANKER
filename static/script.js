const resumesInput = document.getElementById('resumes');
const jobInput = document.getElementById('job_description');
const fileInfo = document.getElementById('fileInfo');
const analyzeBtn = document.getElementById('analyzeBtn');
const overlay = document.getElementById('overlay');
const uploadForm = document.getElementById('uploadForm');
const themeToggle = document.getElementById('themeToggle');

function updateFileInfo() {
  const files = resumesInput.files;
  if (!files || files.length === 0) {
    fileInfo.textContent = 'No files selected';
  } else {
    const names = Array.from(files).map(f => f.name);
    fileInfo.innerHTML = `<strong>${names.length} file(s) selected</strong>: <span class="file-list">${names.join(', ')}</span>`;
  }
  updateButtonState();
}
function updateButtonState() {
  const hasFiles = resumesInput.files && resumesInput.files.length > 0;
  const hasJob = jobInput.value.trim().length > 0;
  analyzeBtn.disabled = !(hasFiles && hasJob);
}
if (resumesInput) resumesInput.addEventListener('change', updateFileInfo);
if (jobInput) jobInput.addEventListener('input', updateButtonState);

if (uploadForm) {
  uploadForm.addEventListener('submit', function (e) {
    overlay.classList.remove('hidden');
    analyzeBtn.disabled = true;
    // safety auto-hide overlay to prevent permanent freeze in case of server error
    setTimeout(()=> overlay.classList.add('hidden'), 14000);
  });
}

// theme toggle
if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    document.body.classList.toggle('dark');
    localStorage.setItem('darkTheme', document.body.classList.contains('dark') ? '1' : '0');
    themeToggle.textContent = document.body.classList.contains('dark') ? '☀️' : '🌙';
  });
  document.addEventListener('DOMContentLoaded', () => {
    if (localStorage.getItem('darkTheme') === '1') {
      document.body.classList.add('dark');
      themeToggle.textContent = '☀️';
    }
  });
}
