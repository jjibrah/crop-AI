import type { PredictionResult } from '../types/prediction'
import { prepareUploadSpecimen } from './imageCompressor'

const API_URL = (import.meta.env.VITE_API_URL || 'https://crop-ai-production-f1b8.up.railway.app').replace(/\/$/, '')

export class PredictionError extends Error {
  constructor(message: string, public readonly code: 'LOW_CONFIDENCE' | 'API_ERROR' = 'API_ERROR', public readonly guidance: string[] = []) {
    super(message)
    this.name = 'PredictionError'
  }
}

function toPredictionResult(payload: Record<string, any>): PredictionResult {
  const prediction = payload.prediction ?? {}
  const recommendation = payload.recommendation ?? {}

  return {
    crop: prediction.crop ?? 'Unknown crop',
    disease: prediction.disease ?? 'Unable to determine disease',
    confidence: Number(prediction.confidence ?? 0) / 100,
    recommendation: recommendation.recommended_action ?? recommendation.cause ?? 'Please consult an agronomist for confirmation.',
    possibleCauses: recommendation.cause ?? 'The model could not provide a cause summary.',
  }
}

function getErrorMessage(data: Record<string, any> | null, fallback: string): string {
  return data?.error?.message ?? data?.message ?? data?.detail?.message ?? fallback
}

export async function predictDisease(image: File): Promise<PredictionResult> {
  const compressedSpecimen = await prepareUploadSpecimen(image)
  const formData = new FormData()
  formData.append('file', compressedSpecimen)

  const response = await fetch(`${API_URL}/predict`, {
    method: 'POST',
    body: formData,
  })

  let data: Record<string, any> | null = null
  try {
    data = await response.json()
  } catch {
    data = null
  }

  if (!response.ok) {
    if (response.status === 422 && data?.success === false && Array.isArray(data?.guidance)) {
      throw new PredictionError(data.message ?? 'The model could not determine the disease reliably.', 'LOW_CONFIDENCE', data.guidance)
    }

    const message = getErrorMessage(data, 'The backend could not process the image.')
    throw new PredictionError(message, 'API_ERROR')
  }

  if (!data?.success) {
    const message = getErrorMessage(data, 'The backend returned an unexpected response.')
    throw new PredictionError(message, 'API_ERROR')
  }

  return toPredictionResult(data)
}
