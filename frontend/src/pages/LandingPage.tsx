import { useState } from 'react'
import { ArrowRight, CheckCircle2, ChevronRight, CloudUpload, Download, Menu, ScanLine, ShieldCheck, Sparkles, X } from 'lucide-react'
import { Brand } from '../components/Brand'
import { Button } from '../components/Button'

const leafImage = 'https://images.unsplash.com/photo-1592982537447-7440770cbfc9?auto=format&fit=crop&w=1400&q=85'
const farmImage = 'https://images.unsplash.com/photo-1464226184884-fa280b87c399?auto=format&fit=crop&w=1400&q=85'

type LandingPageProps = {
  onNavigate: (path: string) => void
}

function AnalysisVisual() {
  return (
    <div className="analysis-visual">
      <img src={leafImage} alt="Close-up of healthy crop leaves" />
      <div className="scanline" />
      <div className="target"><span /><b>LEAF REGION</b></div>
      <div className="visual-label top"><Sparkles size={15} /> Live vision model</div>
      <div className="visual-label result"><small>Detected disease</small><strong>Early blight</strong><em>96.4% confidence</em></div>
      <div className="visual-grid" />
    </div>
  )
}

export default function LandingPage({ onNavigate }: LandingPageProps) {
  const [menu, setMenu] = useState(false)
  const steps = [
    { title: 'Upload', description: 'Upload a clear image of a plant leaf directly from your device.', icon: CloudUpload },
    { title: 'Analyze', description: 'Our deep learning model analyzes the uploaded image and identifies possible crop diseases.', icon: ScanLine },
    { title: 'Insights', description: 'Receive the predicted disease, confidence score, and practical information to help understand the result.', icon: ShieldCheck },
  ]

  const handleDownloadSampleImages = () => {
    // TODO: Expect sample-images.zip in public/sample-images/ directory once added.
    const link = document.createElement('a')
    link.href = '/sample-images/sample-images.zip'
    link.download = 'sample-images.zip'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  return (
    <div id="top">
      <nav>
        <Brand onClick={() => onNavigate('/')} />
        <div className={menu ? 'nav-links open' : 'nav-links'}>
          <a href="#features">Features</a>
          <a href="#technology">Technology</a>
          <a href="#about">About</a>
        </div>
        <Button onClick={() => onNavigate('/detection')}>Analyze a crop <ArrowRight size={16} /></Button>
        <button className="menu" onClick={() => setMenu(!menu)}>{menu ? <X /> : <Menu />}</button>
      </nav>

      <main>
        <section className="hero">
          <div className="hero-copy">
            <p className="eyebrow"><span /> Precision crop diagnostics, made practical</p>
            <h1>Identify plant disease risk <em>before</em> it spreads.</h1>
            <p className="lede">CropAI gives growers early, reliable disease insights from a single leaf image.</p>
            <div className="actions">
              <Button onClick={() => onNavigate('/detection')}>Analyze a crop <ArrowRight size={17} /></Button>
              <Button secondary onClick={() => document.getElementById('technology')?.scrollIntoView({ behavior: 'smooth' })}>Explore technology <ChevronRight size={17} /></Button>
            </div>
          </div>
          <AnalysisVisual />
        </section>

        <section id="features" className="how">
          <div className="section-heading">
            <p className="eyebrow">A clearer path to healthier crops</p>
            <h2>From image upload to actionable insight.</h2>
            <p>Built around the way growers move from observation to decision — quickly, clearly, and with confidence.</p>
          </div>
          <div className="steps">
            {steps.map((step, index) => {
              const Icon = step.icon
              return (
                <article key={step.title}>
                  <b>{String(index + 1).padStart(2, '0')}</b>
                  <div className="step-icon"><Icon size={24} /></div>
                  <h3>{step.title}</h3>
                  <p>{step.description}</p>
                </article>
              )
            })}
          </div>
        </section>

        <section id="technology" className="technology">
          <div className="tech-image">
            <img src={farmImage} alt="Agricultural field at sunrise" />
            <div className="tech-orbit one" />
            <div className="tech-orbit two" />
          </div>
          <div className="tech-copy">
            <p className="eyebrow">Built for fast, informed decisions</p>
            <h2>Deep learning designed to support crop care at a glance.</h2>
            <p>Built on the PlantVillage dataset and powered by deep learning, CropAI helps identify diseases across 38 crop conditions from a single leaf image. Designed to support faster, more informed decisions before disease spreads.</p>
            <div className="feature-list">
              <span><CheckCircle2 /> 38 plant disease classifications</span>
              <span><CheckCircle2 /> 93.59% validated accuracy</span>
              <span><CheckCircle2 /> PyTorch computer vision model</span>
              <span><CheckCircle2 /> Instant AI-powered diagnosis</span>
            </div>
            <Button secondary onClick={() => onNavigate('/detection')}>Try CropAI <ArrowRight size={16} /></Button>
          </div>
        </section>

        <section className="sample-section">
          <div className="sample-card">
            <div className="sample-copy">
              <p className="eyebrow"><Sparkles size={14} /> Dataset & Testing</p>
              <h2>Try CropAI Before Using Your Own Images</h2>
              <p>Download a small collection of healthy and diseased crop leaf images to experience the AI detection system.</p>
            </div>
            <div className="sample-action">
              <Button secondary onClick={handleDownloadSampleImages}>
                <Download size={16} /> Download Sample Images
              </Button>
              <span className="sample-caption">Includes sample images from the PlantVillage dataset.</span>
            </div>
          </div>
        </section>

        <section id="about" className="cta">
          <p className="eyebrow">A more resilient growing future</p>
          <h2>Protect your crops with<br />artificial intelligence.</h2>
          <p>Give your next growing decision the clarity it deserves.</p>
          <Button onClick={() => onNavigate('/detection')}>Start detection <ArrowRight size={17} /></Button>
        </section>
      </main>

      <footer>
        <Brand />
        <span>© 2026 CropAI. Growing better, together.</span>
        <div>
          <a href="#top">Privacy</a>
          <a href="#top">Contact</a>
        </div>
      </footer>
    </div>
  )
}
