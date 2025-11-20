from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
import json
import os
from datetime import datetime
from pathlib import Path

app = FastAPI(
    title="JSON Formatter API",
    docs_url=None,
    redoc_url=None,
    root_path="/jsonformatter"
)

# CORS для доступа из браузера
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Папка для сохранения JSON файлов
STORAGE_DIR = Path("json_storage")
STORAGE_DIR.mkdir(exist_ok=True)


class JSONData(BaseModel):
    content: str
    filename: str = None


@app.get("/")
async def root():
    """Отдаем HTML файл"""
    return FileResponse("json_formatter.html")


@app.post("/api/save")
async def save_json(data: JSONData):
    """Сохранение JSON на сервер"""
    try:
        # Проверка валидности JSON
        json_content = json.loads(data.content)

        # Генерация имени файла
        if data.filename:
            filename = data.filename
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"json_{timestamp}.json"

        # Сохранение
        filepath = STORAGE_DIR / filename
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(json_content, f, ensure_ascii=False, indent=2)

        return {
            "success": True,
            "filename": filename,
            "path": str(filepath),
            "message": "JSON успешно сохранён"
        }
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Невалидный JSON: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сохранения: {str(e)}")


@app.get("/api/load/{filename}")
async def load_json(filename: str):
    """Загрузка JSON с сервера"""
    filepath = STORAGE_DIR / filename

    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Файл не найден")

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = json.load(f)

        return {
            "success": True,
            "filename": filename,
            "content": content
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка загрузки: {str(e)}")


@app.get("/api/list")
async def list_files():
    """Список всех сохранённых JSON файлов"""
    try:
        files = []
        for filepath in STORAGE_DIR.glob("*.json"):
            stat = filepath.stat()
            files.append({
                "filename": filepath.name,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat()
            })

        files.sort(key=lambda x: x['modified'], reverse=True)

        return {
            "success": True,
            "count": len(files),
            "files": files
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка получения списка: {str(e)}")


@app.delete("/api/delete/{filename}")
async def delete_file(filename: str):
    """Удаление JSON файла"""
    filepath = STORAGE_DIR / filename

    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Файл не найден")

    try:
        filepath.unlink()
        return {
            "success": True,
            "message": f"Файл {filename} удалён"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка удаления: {str(e)}")


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    """Обработчик 404 ошибок"""
    return HTMLResponse(content='''
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>404 - Страница не найдена | JSON Formatter</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%);
            color: #e0e0e0;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 2rem;
        }

        .container {
            text-align: center;
            max-width: 600px;
        }

        .error-code {
            font-size: 8rem;
            font-weight: 900;
            background: linear-gradient(135deg, #00ff88, #00ccff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 1rem;
            line-height: 1;
        }

        h1 {
            font-size: 2rem;
            margin-bottom: 1rem;
            color: #ffffff;
        }

        p {
            font-size: 1.1rem;
            color: #888;
            margin-bottom: 2rem;
            line-height: 1.6;
        }

        .btn {
            display: inline-block;
            padding: 1rem 2rem;
            background: linear-gradient(135deg, #00ff88, #00ccff);
            color: #000;
            text-decoration: none;
            border-radius: 8px;
            font-weight: 600;
            font-size: 1rem;
            transition: transform 0.2s, box-shadow 0.2s;
            box-shadow: 0 4px 15px rgba(0, 255, 136, 0.3);
        }

        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 255, 136, 0.4);
        }

        .icon {
            font-size: 4rem;
            margin-bottom: 2rem;
        }

        .reversite {
            margin-top: 2rem;
            font-size: 0.9rem;
            color: #666;
        }

        .reversite a {
            color: #00ff88;
            text-decoration: none;
            transition: color 0.3s;
        }

        .reversite a:hover {
            color: #00ccff;
        }

        @media (max-width: 768px) {
            .error-code {
                font-size: 5rem;
            }

            h1 {
                font-size: 1.5rem;
            }

            p {
                font-size: 1rem;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="icon">{ }</div>
        <div class="error-code">404</div>
        <h1>Страница не найдена</h1>
        <p>К сожалению, запрашиваемая страница не существует. Возможно, она была удалена или вы ввели неверный адрес.</p>
        <a href="/" class="btn">← Вернуться на главную</a>
        <div class="reversite">
            Powered by <a href="https://reversite.net/" target="_blank">REVERSITE</a>
        </div>
    </div>
</body>
</html>
    ''', status_code=404)


if __name__ == "__main__":
    import uvicorn

    print("🚀 JSON Formatter Server запущен!")
    print("📝 URL: http://localhost:8001")
    print("🌐 Public URL: https://reversite.net/jsonformatter")
    print("📂 JSON хранилище:", STORAGE_DIR.absolute())
    uvicorn.run(app, host="0.0.0.0", port=8001)