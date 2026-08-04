import { Leaf } from 'lucide-react'

type BrandProps = {
  onClick?: () => void
}

export function Brand({ onClick }: BrandProps) {
  return (
    <a
      className="brand"
      href="/"
      onClick={(e) => {
        if (onClick) {
          e.preventDefault()
          onClick()
        }
      }}
    >
      <span><Leaf size={20}/></span>Crop<i>AI</i>
    </a>
  )
}

