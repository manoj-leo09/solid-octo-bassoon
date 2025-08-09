import asyncio
from fastapi import FastAPI, File, UploadFile, HTTPException
from deepface import DeepFace
import cv2
import numpy as np
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

@app.on_event("startup")
async def startup_event():
    """
    Load the models on startup to avoid cold starts on first request.
    This is a long-running blocking operation, so we run it in a thread.
    """
    logger.info("Application startup: Loading models...")
    try:
        # Run the blocking model loading in a separate thread
        await asyncio.to_thread(DeepFace.build_model, 'RetinaFace')
        logger.info("RetinaFace model loaded successfully.")
        # You can also preload other models used by analyze here if needed
        await asyncio.to_thread(DeepFace.build_model, 'Age')
        logger.info("Age model loaded successfully.")
        await asyncio.to_thread(DeepFace.build_model, 'Gender')
        logger.info("Gender model loaded successfully.")
        await asyncio.to_thread(DeepFace.build_model, 'Emotion')
        logger.info("Emotion model loaded successfully.")
        logger.info("All models loaded successfully.")
    except Exception as e:
        logger.error(f"Error loading models: {e}")
        # Depending on the use case, you might want to prevent the app from starting
        # raise RuntimeError("Failed to load necessary models")

@app.get("/")
async def root():
    return {"message": "Welcome to the Async Face Recognition API"}

@app.post("/analyze")
async def analyze_face(file: UploadFile = File(...)):
    """
    Analyzes a face in an uploaded image to determine attributes like
    age, gender, and emotion.
    """
    try:
        # Read image contents
        contents = await file.read()
        np_arr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")

        # Run the potentially long-running analysis in a separate thread
        analysis_results = await asyncio.to_thread(
            DeepFace.analyze,
            img_path=img,
            actions=['age', 'gender', 'emotion'],
            detector_backend='retinaface',
            enforce_detection=True # Throw an exception if no face is detected
        )

        # The result is a list of dicts, one for each detected face.
        # For simplicity, we return the first result.
        if isinstance(analysis_results, list) and len(analysis_results) > 0:
            return analysis_results[0]
        else:
            # This part might not be reached if enforce_detection=True,
            # but it's good practice to handle it.
            raise HTTPException(status_code=404, detail="No face detected in the image.")

    except Exception as e:
        logger.error(f"An error occurred during analysis: {e}")
        # DeepFace may raise exceptions for various reasons (e.g., no face detected)
        # We can customize the error response based on the exception.
        if "Face could not be detected" in str(e):
             raise HTTPException(status_code=404, detail="No face could be detected in the image.")
        raise HTTPException(status_code=500, detail=str(e))
