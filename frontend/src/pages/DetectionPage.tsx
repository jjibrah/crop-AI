import { useEffect, useMemo, useRef, useState } from 'react'
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  CloudUpload,
  FileCheck,
  Info,
  LoaderCircle,
  RefreshCw,
  ScanLine,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Trash2,
} from 'lucide-react'
import { Brand } from '../components/Brand'
import { Button } from '../components/Button'
import { predictDisease, PredictionError } from '../services/predictionService'
import type { PredictionResult } from '../types/prediction'

type DetectionPageProps = {
  onBack: () => void
}

export default function DetectionPage({ onBack }: DetectionPageProps) {
  const [selectedImage, setSelectedImage] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string>('')
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [result, setResult] = useState<PredictionResult | null>(null)
  const [isDragging, setIsDragging] = useState(false)
  const [feedback, setFeedback] = useState<{ type: 'warning' | 'error'; message: string; guidance?: string[] } | null>(null)

  const fileInputRef = useRef<HTMLInputElement>(null)

  const acceptedTypes = useMemo(() => ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'], [])

  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl)
      }
    }
  }, [previewUrl])

  const handleFileSelect = (file: File | null) => {
    if (!file) return
    if (!acceptedTypes.includes(file.type)) {
      setFeedback({ type: 'error', message: 'Please upload a JPG, PNG, or WebP image.' })
      return
    }

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl)
    }

    setSelectedImage(file)
    setPreviewUrl(URL.createObjectURL(file))
    setResult(null)
    setFeedback(null)
  }

  const handleAnalyze = async () => {
    if (!selectedImage || isAnalyzing) return
    setIsAnalyzing(true)
    setResult(null)
    setFeedback(null)

    try {
      const prediction = await predictDisease(selectedImage)
      setResult(prediction)
    } catch (error) {
      if (error instanceof PredictionError) {
        setFeedback(
          error.code === 'LOW_CONFIDENCE'
            ? { type: 'warning', message: error.message, guidance: error.guidance }
            : { type: 'error', message: error.message },
        )
      } else {
        console.error('Prediction request failed:', error)
        setFeedback({ type: 'error', message: 'The backend is unavailable right now. Please try again shortly.' })
      }
    } finally {
      setIsAnalyzing(false)
    }
  }

  const resetSelection = () => {
    if (previewUrl) URL.revokeObjectURL(previewUrl)
    setPreviewUrl('')
    setSelectedImage(null)
    setResult(null)
    setFeedback(null)
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    if (!isAnalyzing) {
      setIsDragging(true)
    }
  }

  const handleDragLeave = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setIsDragging(false)
  }

  const handleDrop = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setIsDragging(false)
    if (!isAnalyzing) {
      handleFileSelect(event.dataTransfer.files?.[0] ?? null)
    }
  }

  const openFilePicker = () => {
    if (!isAnalyzing) {
      fileInputRef.current?.click()
    }
  }

  return (
    <div className="detection-root">
      {/* Top Navbar */}
      <header className="detection-nav-header">
        <nav>
          <Brand onClick={onBack} />
          <div className="nav-actions">
            <Button secondary onClick={onBack}>
              <ArrowLeft size={16} /> Back to Overview
            </Button>
          </div>
        </nav>
      </header>

      {/* Main Content Area */}
      <main className="detection-container">
        {/* Page Hero Header */}
        <header className="detection-header">
          <p className="eyebrow">
            <span /> Deep Learning Analysis
          </p>
          <h1>Analyze a Crop</h1>
          <p className="detection-subtitle">
            Upload a plant leaf image and let CropAI identify diseases using deep learning.
          </p>
        </header>

        {/* Two-Column Responsive Layout */}
        <div className="detection-grid">
          {/* LEFT COLUMN: Upload Card */}
          <div className="detection-card upload-column">
            <div className="card-header">
              <h3>Leaf Image Upload</h3>
              <p>Select a clear photo of the affected plant leaf for accurate detection.</p>
            </div>

            <input
              ref={fileInputRef}
              type="file"
              accept=".jpg,.jpeg,.png,.webp"
              onChange={(e) => handleFileSelect(e.target.files?.[0] ?? null)}
              hidden
              disabled={isAnalyzing}
            />

            {!selectedImage ? (
              <div
                className={`dropzone ${isDragging ? 'dragging' : ''}`}
                onDragOver={handleDragOver}
                onDragEnter={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={openFilePicker}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => e.key === 'Enter' && openFilePicker()}
              >
                <div className="upload-icon-wrapper">
                  <CloudUpload size={38} />
                </div>
                <div className="dropzone-text">
                  <strong>Drop your plant leaf image here</strong>
                  <span className="dropzone-or">or</span>
                  <button type="button" className="browse-link" onClick={(e) => { e.stopPropagation(); openFilePicker() }}>
                    Browse your computer
                  </button>
                </div>
                <div className="file-formats">
                  <span>PNG</span>
                  <span>JPG</span>
                  <span>JPEG</span>
                </div>
              </div>
            ) : (
              <div className="preview-container">
                <div className="image-frame">
                  <img src={previewUrl} alt="Selected leaf specimen preview" />
                  <div className="image-badge">
                    <FileCheck size={14} /> Ready for analysis
                  </div>
                </div>

                <div className="file-details-bar">
                  <div className="file-info">
                    <span className="file-name">{selectedImage.name}</span>
                    <span className="file-size">{(selectedImage.size / 1024).toFixed(1)} KB</span>
                  </div>
                  <div className="file-actions">
                    <button
                      type="button"
                      className="icon-action-btn secondary"
                      onClick={openFilePicker}
                      disabled={isAnalyzing}
                      title="Replace image"
                    >
                      <RefreshCw size={15} /> Replace
                    </button>
                    <button
                      type="button"
                      className="icon-action-btn danger"
                      onClick={resetSelection}
                      disabled={isAnalyzing}
                      title="Remove image"
                    >
                      <Trash2 size={15} /> Remove
                    </button>
                  </div>
                </div>

                <div className="analyze-action-wrapper">
                  <Button onClick={() => void handleAnalyze()} disabled={isAnalyzing} className="full-width-btn">
                    {isAnalyzing ? (
                      <>
                        <LoaderCircle size={18} className="spin" /> Analyzing Image...
                      </>
                    ) : (
                      <>
                        Analyze Crop <ArrowRight size={18} />
                      </>
                    )}
                  </Button>
                </div>
              </div>
            )}
          </div>

          {/* RIGHT COLUMN: Prediction Panel */}
          <div className="detection-card prediction-column">
            {isAnalyzing ? (
              /* Loading State */
              <div className="panel-state-card loading-state">
                <div className="spinner-wrapper">
                  <LoaderCircle size={44} className="spin spinner-icon" />
                  <div className="pulse-glow" />
                </div>
                <h3>Analyzing your crop...</h3>
                <p>Extracting visual leaf features and computing neural network predictions.</p>
                <div className="loading-steps">
                  <span><CheckCircle2 size={14} /> Image preprocessed</span>
                  <span><LoaderCircle size={14} className="spin" /> Evaluating 38 disease classes...</span>
                </div>
              </div>
            ) : feedback ? (
              /* Feedback State */
              <div className="panel-state-card feedback-state">
                <div className={`placeholder-icon-circle ${feedback.type === 'warning' ? 'warning' : 'error'}`}>
                  {feedback.type === 'warning' ? <AlertTriangle size={36} /> : <ShieldAlert size={36} />}
                </div>
                <h3>{feedback.type === 'warning' ? 'Analysis incomplete' : 'Analysis could not be completed'}</h3>
                <p>{feedback.message}</p>
                {feedback.guidance && feedback.guidance.length > 0 ? (
                  <ul className="guidance-list">
                    {feedback.guidance.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                ) : null}
                <div className="placeholder-tags">
                  <span>Try another photo</span>
                  <span>Use natural light</span>
                  <span>Keep the leaf centered</span>
                </div>
              </div>
            ) : result ? (
              /* Prediction Result State */
              <div className="result-panel">
                <div className="result-badge-row">
                  <span className="crop-tag">
                    <Sparkles size={13} /> {result.crop}
                  </span>
                  <span className="status-tag">Analysis Complete</span>
                </div>

                <div className="result-heading-group">
                  <p className="eyebrow">Detected Condition</p>
                  <h2 className="disease-title">{result.disease}</h2>
                </div>

                {/* Progress Bar Confidence Section */}
                <div className="confidence-container">
                  <div className="confidence-label-row">
                    <span>Confidence Score</span>
                    <strong className="confidence-value">{(result.confidence * 100).toFixed(1)}%</strong>
                  </div>
                  <div className="progress-track">
                    <div
                      className="progress-fill"
                      style={{ width: `${Math.min(100, Math.max(0, result.confidence * 100))}%` }}
                    />
                  </div>
                </div>

                {/* Recommendation Card */}
                <div className="info-block recommendation-block">
                  <div className="info-header">
                    <ShieldCheck size={18} className="info-icon text-green" />
                    <h4>Recommendation</h4>
                  </div>
                  <p>{result.recommendation}</p>
                </div>

                {/* Possible Causes Card */}
                <div className="info-block causes-block">
                  <div className="info-header">
                    <Info size={18} className="info-icon text-amber" />
                    <h4>Possible Causes</h4>
                  </div>
                  <p>{result.possibleCauses}</p>
                </div>

                <div className="result-footer">
                  <Button secondary onClick={resetSelection}>
                    <RefreshCw size={15} /> Analyze Another Crop
                  </Button>
                </div>
              </div>
            ) : (
              /* Empty Placeholder State */
              <div className="panel-state-card empty-state">
                <div className="placeholder-icon-circle">
                  <ScanLine size={36} />
                </div>
                <h3>No image analyzed yet.</h3>
                <p>
                  Upload a plant leaf image on the left and click <strong>Analyze Crop</strong> to view diagnostic results, confidence score, and recommendations.
                </p>
                <div className="placeholder-tags">
                  <span>38 Classifications</span>
                  <span>PyTorch Model</span>
                  <span>Instant Insights</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  )
}
