# High-Performance Async Face Recognition API

This project provides a high-performance, asynchronous API for face analysis using FastAPI and DeepFace with the RetinaFace detector.

The API is containerized with Docker for easy setup and deployment.

## Features

- **Asynchronous by Design**: Built with FastAPI for high throughput.
- **High-Performance Face Detection**: Uses the state-of-the-art RetinaFace model for accurate face detection.
- **Rich Face Analysis**: Provides analysis of facial attributes including age, gender, and emotion.
- **Containerized**: Dockerfile included for easy and consistent deployment.

## Getting Started

### Prerequisites

- [Docker](https://www.docker.com/get-started) installed on your machine.

### Running the Service

1. **Build the Docker image:**

   ```bash
   docker build -t async-face-recognition .
   ```

2. **Run the Docker container:**

   ```bash
   docker run -p 8000:8000 async-face-recognition
   ```

   The first time you run the container, it will download the necessary deep learning models. This might take a few minutes depending on your internet connection. Subsequent startups will be much faster.

### Using the API

The API will be available at `http://localhost:8000`.

#### Analyze an Image

Send a POST request to the `/analyze` endpoint with an image file to get the facial analysis.

**Example using `curl`:**

```bash
curl -X POST -F "file=@/path/to/your/image.jpg" http://localhost:8000/analyze
```

Replace `/path/to/your/image.jpg` with the actual path to an image file on your system.

**Successful Response:**

If a face is detected, you will receive a JSON response with the analysis, similar to this:

```json
{
  "region": {
    "x": 142,
    "y": 83,
    "w": 154,
    "h": 154
  },
  "dominant_emotion": "happy",
  "emotion": {
    "angry": 0.01,
    "disgust": 0.0,
    "fear": 0.02,
    "happy": 99.89,
    "sad": 0.05,
    "surprise": 0.01,
    "neutral": 0.02
  },
  "age": 32,
  "gender": {
    "Woman": 99.99,
    "Man": 0.01
  }
}
```

**Error Responses:**

- If no face is detected, you will receive a `404 Not Found` with the detail: `"No face could be detected in the image."`
- If the uploaded file is not a valid image, you will receive a `400 Bad Request`.
- For other server-side errors, you will receive a `500 Internal Server Error`.

## Project Structure

```
.
├── Dockerfile
├── README.md
├── requirements.txt
└── src
    └── main.py
```

- `Dockerfile`: Defines the container for the application.
- `README.md`: This file.
- `requirements.txt`: Python dependencies.
- `src/main.py`: The FastAPI application code.
