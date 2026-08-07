# Frontend

This project uses a React + Vite single-page application built with TypeScript to deliver the CropAI user experience.

## Architecture

- `src/main.tsx` boots the React application and loads global styles.
- `src/App.tsx` implements client-side routing between the landing page and detection page.
- `src/pages/LandingPage.tsx` renders the product overview, feature highlights, and getting started CTA.
- `src/pages/DetectionPage.tsx` handles leaf specimen selection, client-side compression, progress states, and prediction results.

## Key Services & Utilities

- `src/services/imageCompressor.ts` (`prepareUploadSpecimen`):
  - Canvas-based image preprocessor.
  - Resizes uploaded leaf photos to a maximum dimension of 512px maintaining aspect ratio.
  - Encodes images into high-efficiency JPEG (0.85 quality) to ensure small file size (~15–30 KB) and 100% server compatibility.
- `src/services/predictionService.ts`:
  - API client layer for `POST /predict`.
  - Automatically calls `prepareUploadSpecimen` before creating `FormData`.
  - Transforms API responses into frontend `PredictionResult` objects.
  - Throws typed `PredictionError` for low-confidence warnings or service failures.

## Client Flow

1. User selects or drops a leaf image file (JPG, JPEG, PNG, or WebP).
2. `DetectionPage` validates file selection locally.
3. `prepareUploadSpecimen()` compresses the image client-side to 512px JPEG format.
4. The compressed specimen is uploaded to `/predict`.
5. UI displays appropriate state:
   - Spinner / feature extraction loading state
   - Diagnostic results card (crop, disease, confidence score, recommendations, possible causes)
   - Low-confidence warning with guidance tips
   - Service error alert

## Configuration

- Environment setting `VITE_API_URL` configures the backend endpoint URL.
- Production endpoint: `https://crop-ai-production-f1b8.up.railway.app`
- Local development fallback: `http://localhost:8000`
