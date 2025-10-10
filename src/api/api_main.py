from fastapi import FastAPI, HTTPException
from typing import List, Dict
import os
import json
import asyncio
from pathlib import Path
from datetime import datetime
from pydantic import BaseModel
from src.config import Settings
from src.logger import pipeline_logger
from src.main import prepare_files, process_pipeline


app = FastAPI(title="Video Processing API")


@app.post("/generate-files-api")
async def generate_files_endpoint(input_data: List[Dict]):
    """
    Stage 1 — Accept JSON list from Postman, save it to a temp folder, 
    then generate .py/.txt files using the existing pipeline.
    """
    try:
        # 1️⃣ Save raw JSON to temp folder
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_dir = os.path.join(Settings.TEMP_GENERATED_FOLDER, f"batch_{timestamp}")
        os.makedirs(temp_dir, exist_ok=True)

        temp_json_path = os.path.join(temp_dir, "input_data.json")
        with open(temp_json_path, "w", encoding="utf-8") as f:
            json.dump(input_data, f, indent=2)

        pipeline_logger.info(f"📄 JSON saved in temp folder: {temp_json_path}")

        # 2️⃣ Temporarily override the JSON path in Settings so pipeline picks Postman JSON
        old_json_path = Settings.JSON_FILE_PATH  # save old path
        Settings.JSON_FILE_PATH = temp_json_path

        try:
            # 3️⃣ Call existing pipeline to generate .py/.txt files
            # (these files will still be saved in the paths your pipeline already defines)
            generated_files = prepare_files(
                run_from=Settings.RUN_FROM,
                generate_new_files=True,
                file_types=Settings.FILE_TYPES
            )
        finally:
            # 4️⃣ Restore original JSON path
            Settings.JSON_FILE_PATH = old_json_path

        return {
            "status": "success",
            "json_saved_in": temp_dir,
            "generated_files": generated_files
        }

    except Exception as e:
        pipeline_logger.exception("❌ Error generating files")
        raise HTTPException(status_code=500, detail=str(e))


class VideoRequest(BaseModel):
    path: str


@app.post("/generate-videos-api")
async def generate_videos_endpoint(request: VideoRequest):
    """
    Stage 2 — Accept folder path where .py/.txt files are located,
    run video+audio generation pipeline using existing functions.
    """
    try:
        py_txt_path = request.path
        if not os.path.exists(py_txt_path):
            raise HTTPException(status_code=400, detail=f"Path does not exist: {py_txt_path}")

        # ✅ Reuse existing code to fetch all .py and .txt files recursively
        py_files = [f.as_posix() for f in Path(py_txt_path).rglob("*.py")]
        txt_files = [f.as_posix() for f in Path(py_txt_path).rglob("*.txt")]

        if not py_files or not txt_files:
            raise HTTPException(
                status_code=400,
                detail=f"No .py or .txt files found in folder: {py_txt_path}"
            )

        # Match your pipeline expected format
        generated_files = [{"py_files": py_files, "txt_files": txt_files}, py_txt_path]

        # Run the pipeline asynchronously
        output_path = await process_pipeline(
            generated_files,
            Settings.VIDEO_PROCESSOR,
            Settings.AUDIO_PROCESSOR,
            Settings.RUN_FROM
        )

        pipeline_logger.info(f"🎬 Final video saved at: {output_path}")
        return {
            "status": "success",
            "final_video": output_path
        }

    except Exception as e:
        pipeline_logger.exception("❌ Error during video generation")
        raise HTTPException(status_code=500, detail=str(e))