
# RoadSeg-AI: Video Semantic Segmentation

This project provides an end-to-end solution for converting input videos into semantic segmentation videos. It features a FastAPI backend for video processing and a modern React frontend for user interaction.

## Features

- Upload and segment videos through a web interface
- Adjustable overlay transparency and frame stride
- Download and preview segmented results
- Docker support for easy deployment

## Getting Started

### Backend Setup

1. Create and activate a Python virtual environment:
	```bash
	python -m venv .venv
	# On Windows:
	.venv\Scripts\activate
	# On Unix/macOS:
	source .venv/bin/activate
	```
2. Install dependencies:
	```bash
	pip install -r backend/requirements.txt
	```
3. Start the API server:
	```bash
	uvicorn app.main:app --reload --app-dir backend
	```
	The API will be available at [http://localhost:8000](http://localhost:8000).

### Frontend Setup

1. In a new terminal, navigate to the frontend directory:
	```bash
	cd frontend
	npm install
	npm run dev
	```
	The app will be available at [http://localhost:5173](http://localhost:5173).

### Usage

1. Open the frontend in your browser.
2. Upload a short video (10–20 seconds recommended for testing).
3. Adjust overlay and frame stride settings as needed.
4. Click **Segment Video** to process. The result will be displayed and available for download.

### Docker (Optional)

To run both backend and frontend using Docker Compose:

```bash
docker compose up --build
```

## Project Structure

```
backend/
  app/
	 __init__.py
	 main.py
	 segmentation.py
	 video_utils.py
  requirements.txt
  Dockerfile
frontend/
  index.html
  package.json
  tsconfig.json
  postcss.config.cjs
  tailwind.config.js
  vite.config.ts
  Dockerfile
  src/
	 main.tsx
	 App.tsx
	 styles.css
docker-compose.yml
README.md
```

## Notes

- The backend uses DeepLabV3-ResNet50 for segmentation by default. For domain-specific results, you can update the model in `backend/app/segmentation.py`.
- For large or high-resolution videos, increase the frame stride or downscale the input for faster processing.
