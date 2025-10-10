
from pathlib import Path

class Settings:
    RUN_FROM = "local" 
    GENERATE_NEW_FILES = False
    VIDEO_PROCESSOR = "manim"
    AUDIO_PROCESSOR = "kokoro"
    FILE_TYPES = ["py", "txt"]


    JSON_FILE_PATH = Path(r"C:\Vivek_Main\API_tutor\json_files\Pythagoras.json")

    TEMP_GENERATED_FOLDER = Path(r"C:\Vivek_Main\API_tutor\json_files")

    POSTGRES = {
        "host": "localhost",
        "port": 5432,
        "user": "vivek",
        "password": "8811",
        "dbname": "airlines_flights_data",
        "table": "videos",
    }

    SCRIPT_QUERY = "SELECT script_seq, script_for_manim, script_voice_over FROM scripts_table;"

    debugging = False
