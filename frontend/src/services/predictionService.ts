import type { PredictionResult } from '../types/prediction'

/**
 * Replace the mock response below with:
 * fetch('/api/predict', { method: 'POST', body: formData })
 * when the FastAPI service is available.
 */
export async function predictDisease(image: File): Promise<PredictionResult> {
  const formData = new FormData()
  formData.append('image', image)
  await new Promise((resolve) => window.setTimeout(resolve, 1800))

  return {
    crop: 'Tomato',
    disease: 'Early Blight',
    confidence: 0.964,
    recommendation: 'Monitor affected plants and remove infected leaves to reduce disease spread.',
    possibleCauses: 'Warm, humid conditions and fungal spores carried by wind, water, or contaminated tools.',
  }
}
