# Frontend

This project uses a React + Vite single-page app to provide the CropAI user experience.

## Architecture

- `src/main.tsx` boots the React app and loads global styles.
- `src/App.tsx` implements a minimal client-side router with two routes: the landing page and the detection page.
- `src/pages/LandingPage.tsx` is the marketing and product overview page.
- `src/pages/DetectionPage.tsx` is the interactive upload flow where users select an image, trigger inference, and view results.

## Key components

- `src/components/Brand.tsx`: renders the CropAI brand link and logo.
- `src/components/Button.tsx`: a reusable button wrapper with primary/secondary styles.
- `src/styles.css`: the single CSS file for layout, cards, upload UX, feedback states, and responsive behavior.

## Prediction integration

- `src/services/predictionService.ts` is the API layer.
- It builds `FormData` with a `file` field and sends it to the backend `POST /predict` endpoint.
- The service reads the backend response and converts the returned prediction shape into the frontend `PredictionResult` model.
- It also throws a `PredictionError` when the backend returns a low-confidence result or any API failure.

## Client flow

1. User selects or drops a JPG/PNG image.
2. `DetectionPage` validates the file type locally.
3. The image is uploaded to the backend via `predictDisease()`.
4. The UI shows one of these states:
   - loading / analysis in progress
   - prediction result with crop, disease, confidence, recommendation and cause
   - backend warning for low-confidence predictions
   - backend error for invalid uploads or service failures

## Types

- `src/types/prediction.ts` defines the frontend prediction contract:
  - `crop`
  - `disease`
  - `confidence` (normalized to `0..1`)
  - `recommendation`
  - `possibleCauses`

## Configuration

- The frontend uses `VITE_API_URL` to point to the backend service.
- If `VITE_API_URL` is unset, it defaults to `http://127.0.0.1:8000`.

## Notes

- The frontend is intentionally small and presentational.
- It does not contain any model logic.
- The app expects the backend to perform all validation, inference, and catalog lookup.
