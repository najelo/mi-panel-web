import os
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Mi Panel de Almacenamiento")

STORAGE_DIR = os.getenv("UPLOAD_DIR", "./storage")
os.makedirs(STORAGE_DIR, exist_ok=True)

# Interfaz visual integrada en HTML/CSS moderno
@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <title>Mi Panel Personal</title>
        <style>
            body { font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 40px; }
            .container { max-width: 800px; margin: auto; background: #1e293b; padding: 30px; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.5); }
            h1 { color: #38bdf8; }
            input[type="file"] { margin: 20px 0; padding: 10px; background: #334155; border: none; color: white; border-radius: 6px; width: 100%; }
            button { background: #0ea5e9; color: white; border: none; padding: 12px 20px; border-radius: 6px; cursor: pointer; font-weight: bold; width: 100%; }
            button:hover { background: #0284c7; }
            ul { list-style: none; padding: 0; margin-top: 20px; }
            li { background: #334155; margin-bottom: 8px; padding: 10px 15px; border-radius: 6px; display: flex; justify-content: space-between; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📂 Mi Panel de Almacenamiento</h1>
            <form id="uploadForm">
                <input type="file" id="fileInput" required>
                <button type="submit">Subir Archivo</button>
            </form>
            <h2>Archivos Guardados:</h2>
            <ul id="fileList">Cargando...</ul>
        </div>
        <script>
            async function loadFiles() {
                const res = await fetch('/files');
                const files = await res.json();
                const list = document.getElementById('fileList');
                list.innerHTML = files.map(f => `<li><span>${f}</span></li>`).join('');
            }
            document.getElementById('uploadForm').onsubmit = async (e) => {
                e.preventDefault();
                const formData = new FormData();
                formData.append('file', document.getElementById('fileInput').files[0]);
                await fetch('/upload', { method: 'POST', body: formData });
                loadFiles();
            };
            loadFiles();
        </script>
    </body>
    </html>
    """

@app.get("/files")
async def list_files():
    if not os.path.exists(STORAGE_DIR):
        return []
    return os.listdir(STORAGE_DIR)

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    file_path = os.path.join(STORAGE_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())
    return {"filename": file.filename, "status": "Guardado con éxito"}
